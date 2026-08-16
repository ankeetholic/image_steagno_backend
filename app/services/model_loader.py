import os
import tensorflow as tf
from tensorflow.keras.layers import Input, Conv2D, concatenate, GaussianNoise
from tensorflow.keras.models import Model
from app.core.config import settings
from app.core.logger import logger

beta = 1.0
alpha = 0.84


def l1_ssim_loss(y_true, y_pred):
    l1 = tf.reduce_mean(tf.abs(y_true - y_pred))
    ssim = 1.0 - tf.reduce_mean(tf.image.ssim(y_true, y_pred, max_val=1.0))
    return alpha * ssim + (1.0 - alpha) * l1


def rev_loss(s_true, s_pred):
    return beta * l1_ssim_loss(s_true, s_pred)


def full_loss(y_true, y_pred):
    s_true, c_true = y_true[..., 0:3], y_true[..., 3:6]
    s_pred, c_pred = y_pred[..., 0:3], y_pred[..., 3:6]
    s_loss = rev_loss(s_true, s_pred)
    c_loss = l1_ssim_loss(c_true, c_pred)
    return c_loss + s_loss


def build_encoder(input_size=(None, None, 3)):
    input_S = Input(shape=input_size, name='input_S')
    input_C = Input(shape=input_size, name='input_C')

    # Prep network
    x3 = Conv2D(50, (3, 3), padding='same', activation='relu', name='conv_prep0_3x3')(input_S)
    x4 = Conv2D(10, (4, 4), padding='same', activation='relu', name='conv_prep0_4x4')(input_S)
    x5 = Conv2D(5, (5, 5), padding='same', activation='relu', name='conv_prep0_5x5')(input_S)
    x = concatenate([x3, x4, x5])

    x3 = Conv2D(50, (3, 3), padding='same', activation='relu', name='conv_prep1_3x3')(x)
    x4 = Conv2D(10, (4, 4), padding='same', activation='relu', name='conv_prep1_4x4')(x)
    x5 = Conv2D(5, (5, 5), padding='same', activation='relu', name='conv_prep1_5x5')(x)
    x = concatenate([x3, x4, x5])
    x = concatenate([input_C, x])

    # Hiding network
    for i in range(5):
        x3 = Conv2D(50, (3, 3), padding='same', activation='relu', name=f'conv_hid{i}_3x3')(x)
        x4 = Conv2D(10, (4, 4), padding='same', activation='relu', name=f'conv_hid{i}_4x4')(x)
        x5 = Conv2D(5, (5, 5), padding='same', activation='relu', name=f'conv_hid{i}_5x5')(x)
        x = concatenate([x3, x4, x5])

    output_Cprime = Conv2D(3, (3, 3), padding='same', activation='sigmoid', name='output_C')(x)
    return Model(inputs=[input_S, input_C], outputs=output_Cprime, name='Encoder')


def build_decoder(input_size=(None, None, 3)):
    reveal_input = Input(shape=input_size, name='reveal_input')
    input_with_noise = GaussianNoise(0.01, name='output_C_noise')(reveal_input)
    x = input_with_noise

    for i in range(5):
        x3 = Conv2D(50, (3, 3), padding='same', activation='relu', name=f'conv_rev{i}_3x3')(x)
        x4 = Conv2D(10, (4, 4), padding='same', activation='relu', name=f'conv_rev{i}_4x4')(x)
        x5 = Conv2D(5, (5, 5), padding='same', activation='relu', name=f'conv_rev{i}_5x5')(x)
        x = concatenate([x3, x4, x5])

    output_Sprime = Conv2D(3, (3, 3), padding='same', activation='sigmoid', name='output_S')(x)
    return Model(inputs=reveal_input, outputs=output_Sprime, name='Decoder')


def build_autoencoder(input_size=(None, None, 3)):
    input_S = Input(shape=input_size, name='main_input_S')
    input_C = Input(shape=input_size, name='main_input_C')

    encoder = build_encoder(input_size)
    decoder = build_decoder(input_size)

    output_Cprime = encoder([input_S, input_C])
    output_Sprime = decoder(output_Cprime)

    autoencoder = Model(
        inputs=[input_S, input_C],
        outputs=concatenate([output_Sprime, output_Cprime])
    )
    autoencoder.compile(optimizer='adam', loss=full_loss)
    return encoder, decoder, autoencoder


class ModelLoader:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ModelLoader, cls).__new__(cls)
            cls._instance.is_loaded = False
            cls._instance.encoder = None
            cls._instance.decoder = None
            cls._instance.autoencoder = None
        return cls._instance

    def load_model(self):
        if self.is_loaded:
            logger.info("Model is already loaded in memory.")
            return

        models_dir = settings.MODELS_DIR
        logger.info(f"Scanning for AI models in directory: '{models_dir}'...")

        encoder, decoder, autoencoder = build_autoencoder((None, None, 3))

        h5_path = os.path.join(models_dir, "model_weights.weights.h5")
        keras_path = os.path.join(models_dir, "model.keras")

        if os.path.exists(h5_path):
            try:
                autoencoder.load_weights(h5_path)
                self.encoder = autoencoder.get_layer('Encoder')
                self.decoder = autoencoder.get_layer('Decoder')
                self.autoencoder = autoencoder
                self.is_loaded = True
                logger.info(f"Successfully loaded model weights from: {os.path.basename(h5_path)}")
                return
            except Exception as e:
                logger.warning(f"Failed to load H5 model weights: {e}")

        if os.path.exists(keras_path):
            try:
                custom_objects = {
                    'l1_ssim_loss': l1_ssim_loss,
                    'rev_loss': rev_loss,
                    'full_loss': full_loss
                }
                loaded = tf.keras.models.load_model(keras_path, custom_objects=custom_objects, compile=False)
                self.autoencoder = loaded
                try:
                    self.encoder = loaded.get_layer('Encoder')
                    self.decoder = loaded.get_layer('Decoder')
                except Exception:
                    self.encoder = encoder
                    self.decoder = decoder
                self.is_loaded = True
                logger.info(f"Successfully loaded full Keras model from: {os.path.basename(keras_path)}")
                return
            except Exception as e:
                logger.warning(f"Failed to load .keras model: {e}")

        # Fallback to fresh compiled model
        self.encoder = encoder
        self.decoder = decoder
        self.autoencoder = autoencoder
        self.is_loaded = True
        logger.info("Initialized fresh model architecture in memory.")

    def run_encoder(self, secret_tensor, cover_tensor):
        if not self.is_loaded or self.encoder is None:
            self.load_model()
        return self.encoder.predict([secret_tensor, cover_tensor], verbose=0)

    def run_decoder(self, stego_tensor):
        if not self.is_loaded or self.decoder is None:
            self.load_model()
        return self.decoder.predict(stego_tensor, verbose=0)


model_loader = ModelLoader()
