# Arduino Add-on Libraries for AmebaD

Optional Arduino libraries for the Realtek AmebaD platform (RTL8722DM, RTL8720DN, RTL8720DF, etc.).
These are **not** included in the default Arduino Boards Manager installation. Users must manually
install them via **Sketch > Include Library > Add .ZIP Library** or by copying the folders into
the Arduino `libraries/` directory.

> For the built-in libraries that ship with the SDK, see `Arduino_package/hardware/libraries/`.

---

## Library Catalog

### Cryptography

| Library | Directory | Version | Description | Author | Boards |
|---------|-----------|---------|-------------|--------|--------|
| AES in CBC Mode | `AES_in_CBC_mode/` | - | AES encryption in CBC mode for microcontrollers. Includes encrypt/decrypt with PKCS7 padding. | zhouyangchao (modified) | RTL8720DN, ESP32, STM32, Teensy |
| AES + Blowfish in CBC Mode | `AES_plus_Blowfish_in_CBC_mode/` | - | Combined AES + Blowfish dual-layer encryption in CBC mode, with optional integrity verification (HMAC). | Community (multiple) | RTL8720DN, ESP32 |

### Display

| Library | Directory | Version | Description | Author | Boards |
|---------|-----------|---------|-------------|--------|--------|
| AmebaEink | `AmebaEink/` | 1.0.0 | E-Paper/E-Ink display driver supporting 2.9", 4.2", 7.5" panels (including v2 and tri-color variants). Includes QR code generation on e-ink. | Realtek / Waveshare | AmebaD |
| Amebad HMI MQTT | `Amebad_HMI_MQTT/` | 1.0.0 | Human-Machine Interface (Nextion HMI display) with MQTT integration for IoT dashboards. Includes PZEM-004T energy monitor example. | louisguan | RTL8722DM |

### Camera

| Library | Directory | Version | Description | Author | Boards |
|---------|-----------|---------|-------------|--------|--------|
| Ameba ArduCAM | `Ameba_ArduCAM/` | - | ArduCAM camera module driver (OV2640, OV3640, OV5640, OV5642, etc.) for image capture, video streaming, SD card storage. Includes Windows host application. | ArduCAM (Ameba port) | AmebaD |

### AI / Machine Learning

| Library | Directory | Version | Description | Author | Boards |
|---------|-----------|---------|-------------|--------|--------|
| Ameba TensorFlow Lite | `Ameba_TensorFlowLite/` | 2.1.0-ALPHA | TensorFlow Lite for Microcontrollers. Run ML models (person detection, gesture recognition, speech commands, hello world) on-device. | TensorFlow Authors / Realtek | AmebaD |

### Motor Control

| Library | Directory | Version | Description | Author | Boards |
|---------|-----------|---------|-------------|--------|--------|
| AmebaMotors | `AmebaMotors/` | 1.0.0 | L298N motor driver for 2WD car projects. Includes web control, mobile control, MPU6050 gyro control, and UVC camera integration examples. | Realtek | AmebaD |

### Sensors & Communication

| Library | Directory | Version | Description | Author | Boards |
|---------|-----------|---------|-------------|--------|--------|
| AmebaOneWire | `AmebaOneWire/` | 2.3.2 | 1-Wire protocol library (Dallas/Maxim). Supports DS18x20 temperature sensors, DS2408 switches, DS250x PROM. | Paul Stoffregen (Ameba port) | AmebaD, others |
| RFID-RC522 | `RFID-RC522/` | 1.1.8 | MFRC522 RFID reader/writer via SPI. Read/write MIFARE cards and tags (ISO/IEC 14443A). Includes UID change, cloning, and authentication examples. | miguelbalboa (Ameba port by Realtek) | AmebaD, others |

### Timing

| Library | Directory | Version | Description | Author | Boards |
|---------|-----------|---------|-------------|--------|--------|
| DS1307RTC | `DS1307RTC/` | 1.4.1 | DS1307 Real-Time Clock chip driver over I2C. Companion to the Time library. | Michael Margolis / Paul Stoffregen | AmebaD, others |
| Time | `Time/` | 1.6.1 | Timekeeping library providing date/time functions. Supports sync from GPS, NTP, RTC, or serial. | Michael Margolis / Paul Stoffregen | AmebaD, others |

### Security (Password Manager)

| Library | Directory | Version | Description | Author | Boards |
|---------|-----------|---------|-------------|--------|--------|
| Midbar (RTL8720DN) | `Midbar_RTL8720DN/` | - | Encrypted password vault stored in flash. Uses AES + Blowfish encryption. Includes companion Arduino firmware for input device and a clear-flash utility. | Nordgaren | RTL8720DN |
| Midbar (RTL8720DN + Arduino Uno) | `Midbar_RTL8720DN_Arduino_Uno/` | - | Extended Midbar with Arduino Uno as input controller (PS2 keyboard or N64 controller). Two-device architecture for secure credential entry. | Nordgaren | RTL8720DN + Arduino Uno |

### Gaming (Arduboy Emulation)

The `Ameba_Arduboy/` directory contains libraries for running Arduboy-compatible games on AmebaD with an SSD1306 OLED display:

| Library | Directory | Version | Description | Author |
|---------|-----------|---------|-------------|--------|
| Arduboy | `Ameba_Arduboy/Arduboy/` | 1.1.1 | Original Arduboy library (display, audio, buttons, sprites). Ported for AmebaD. | Arduboy team |
| Arduboy2 | `Ameba_Arduboy/Arduboy2/` | 6.0.0 | Improved Arduboy library v2 with better sprite support, font rendering, beep/tone. | MLXXXp |
| ArduboyPlaytune | `Ameba_Arduboy/ArduboyPlaytune/` | 1.0.4 | Polyphonic tone/tune player for Arduboy games. | Chris J. Martinez / MLXXXp |
| EEPROM | `Ameba_Arduboy/EEPROM/` | 1.0.0 | EEPROM emulation for AmebaD (using flash). Required by Arduboy for save-game data. | Realtek |

---

## Directory Structure

```
Arduino_zip_libraries/
├── AES_in_CBC_mode/              # AES encryption (CBC mode)
├── AES_plus_Blowfish_in_CBC_mode/# AES+Blowfish dual encryption
├── Ameba_Arduboy/                # Arduboy game console emulation
│   ├── Arduboy/                  #   Original Arduboy library
│   ├── Arduboy2/                 #   Arduboy2 improved library
│   ├── ArduboyPlaytune/          #   Music/tune player
│   └── EEPROM/                   #   EEPROM emulation for AmebaD
├── Ameba_ArduCAM/                # Camera module driver
├── Ameba_TensorFlowLite/         # TensorFlow Lite for MCU
├── Amebad_HMI_MQTT/              # Nextion HMI + MQTT
├── AmebaEink/                    # E-Paper display driver
├── AmebaMotors/                  # L298N motor/car control
├── AmebaOneWire/                 # 1-Wire protocol (DS18x20 etc.)
├── DS1307RTC/                    # DS1307 RTC chip driver
├── Midbar_RTL8720DN/             # Encrypted password manager
├── Midbar_RTL8720DN_Arduino_Uno/ # Password manager (dual-device)
├── RFID-RC522/                   # MFRC522 RFID reader (SPI)
├── Time/                         # Date/time functions
└── README.md                     # This file
```

## Installation

### Arduino IDE
1. Download the library folder (or re-zip it)
2. In Arduino IDE: **Sketch > Include Library > Add .ZIP Library**
3. Or copy the folder directly to `~/Arduino/libraries/`

### PlatformIO
Add the library directory to `lib_deps` in your `platformio.ini`, or copy it into the project's `lib/` folder.

## Compatibility Notes

- Libraries prefixed with `Ameba` or `Amebad` are specifically ported/designed for Realtek AmebaD boards
- Libraries like `Time`, `DS1307RTC`, `AmebaOneWire`, and `RFID-RC522` are community libraries adapted for AmebaD compatibility
- The `Midbar` projects are complete application firmware, not reusable libraries — they are standalone encrypted password vault implementations
- `Ameba_TensorFlowLite` requires enabling TFLite in the Arduino IDE board menu (**Tools > TensorFlow Lite > Enable**)
