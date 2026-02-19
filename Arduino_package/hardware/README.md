# Arduino Hardware Package

This is the core of the AmebaD Arduino SDK. It follows the standard
[Arduino Hardware Package](https://arduino.github.io/arduino-cli/latest/platform-specification/)
structure and provides everything needed to compile, link, and upload Arduino sketches for AmebaD boards.

## Key Configuration Files

| File | Purpose |
|------|---------|
| `boards.txt` | Defines all supported boards (MCU, clock, variant, upload speed, menu options) |
| `platform.txt` | Compiler flags, linker flags, post-build recipe, upload recipe |
| `programmers.txt` | Programmer definitions (empty - AmebaD uses UART upload) |

## Directory Structure

### `cores/ambd/` - Arduino Core

The standard Arduino API implementation for AmebaD. Key files:

| File | Description |
|------|-------------|
| `main.cpp` | Entry point: wraps `setup()`/`loop()` in a FreeRTOS task (16KB stack, `osPriorityLow`) |
| `Arduino.h` | Top-level include. Optionally redirects `printf`/`malloc` to Realtek ROM implementations |
| `wiring_digital.c` | `pinMode()`, `digitalWrite()`, `digitalRead()` |
| `wiring_analog.c` | `analogRead()`, `analogWrite()` |
| `UARTClassOne.cpp` | Hardware Serial1 (UART) |
| `UARTClassTwo.cpp` | Hardware Serial2 (UART) |
| `LOGUARTClass.cpp` | Log UART (Serial) |
| `ard_socket.c` | BSD socket wrapper over the Realtek network stack |
| `ard_ssl.c` | TLS/SSL wrapper over mbedTLS |
| `wifi_drv.cpp` | Low-level WiFi driver interface |
| `IPAddress.cpp` | IPv4 address class |
| `IPv6Address.cpp` | IPv6 address class |
| `WString.cpp` | Arduino `String` class |
| `Print.cpp` / `Stream.cpp` | Base I/O classes |

### `libraries/` - 26 Built-in Libraries

| Library | Category | Description |
|---------|----------|-------------|
| WiFi | Connectivity | WiFiClient, WiFiServer, WiFiSSLClient, WiFiUdp, IPv6 support |
| BLE | Connectivity | Full BLE 5.0 stack: GATT, HID (keyboard/mouse/gamepad), scan, security |
| MQTTClient | Connectivity | PubSubClient MQTT client |
| Http | Connectivity | HTTP client with Base64 encoding |
| MDNS | Connectivity | mDNS / Bonjour service discovery |
| NTPClient | Connectivity | NTP time synchronization |
| OTA | Connectivity | Over-the-air firmware update |
| SPI | Bus | SPI bus + ILI9341 TFT LCD, ADXL313 accelerometer examples |
| Wire | Bus | I2C bus + LCD, I2C I/O expander examples |
| SoftwareSerial | Bus | Software serial + GPS, PMS3003 examples |
| USB | Bus | USB CDC serial and HID device |
| GPIO | Peripheral | DHT temperature/humidity sensor |
| Analog | Peripheral | Servo motor control |
| IRDevice | Peripheral | Infrared TX/RX with protocol support |
| WS2812B | Peripheral | NeoPixel / addressable LED strip |
| AudioCodec | Media | Audio record/playback, FFT analysis |
| TensorFlowLite | AI/ML | TensorFlow Lite for Microcontrollers (person detection, gestures) |
| FlashMemory | Storage | Flash memory read/write |
| Preferences | Storage | NVS-style key-value persistent storage (git submodule) |
| FatfsSDIO | Storage | FAT filesystem over SDIO (SD card) |
| RTC | Timing | Real-time clock |
| GTimer | Timing | Hardware general-purpose timers |
| Watchdog | System | Hardware watchdog timer |
| PowerSave | System | Sleep and low-power modes |
| Sys | System | System utilities |
| Debugging | System | Debug helpers |

### `variants/` - Board Pin Mappings

Each board has a subdirectory with `variant.h`, `variant.cpp`, and `pins_arduino.h` defining the pin-to-pad mapping.

| Directory | Board(s) |
|-----------|----------|
| `rtl8722dm/` | AMB21 / AMB22 (29 GPIO, 13 PWM) |
| `rtl8722dm_mini/` | AMB23 |
| `rtl8720dn_bw16/` | BW16 / BW16-TypeC (13 GPIO, 4 PWM) |
| `sparkfun_thingplus-awcu488/` | SparkFun AzureWave Thing Plus |
| `ameba_amb25_amb26/` | AMB25 / AMB26 |
| `u-blox_nora-w30/` | u-blox NORA-W30 |
| `sparkfun_thingplus-nora-w306/` | SparkFun NORA-W306 |
| `datalogger_amb26/` | Datalogger Kevin's Lab |
| `common_libs/` | Shared precompiled `.a` libraries and linker scripts (see below) |

### `variants/common_libs/` - Precompiled Libraries

20+ precompiled static libraries linked into every build:

| Library | Description |
|---------|-------------|
| `lib_arduino.a` | Core Realtek HAL/SDK (14.6 MB) |
| `lib_wlan.a` | WiFi / WLAN driver |
| `btgap.a` | Bluetooth GAP SDK |
| `lib_arduino_mbedtls240.a` | mbedTLS 2.4.0 (TLS/crypto) |
| `lib_cmsis_dsp.a` | CMSIS DSP functions |
| `lib_httpc.a` / `lib_httpd.a` | HTTP client / server |
| `lib_coap.a` | CoAP protocol |
| `lib_mdns.a` | mDNS |
| `lib_websocket.a` | WebSocket |
| `lib_usbd.a` / `lib_usbh.a` | USB device / host |
| `lib_pmc_hp.a` / `lib_pmc_lp.a` | Power management (HP/LP cores) |
| `lib_m4a_self.a` | Audio codec |

Also contains linker scripts (`amebad_img2_is_arduino_std.ld`, `amebad_img2_is_arduino_rtl.ld`) and ROM symbol tables.

### `system/` - Realtek SDK

The full Realtek AmebaD SDK providing the underlying platform:

| Path | Component |
|------|-----------|
| `component/os/freertos/` | FreeRTOS v10.2.0 kernel + CMSIS-OS wrapper |
| `component/common/network/lwip/` | LwIP v2.0.2 TCP/IP stack |
| `component/common/network/ssl/` | mbedTLS 2.4.0 |
| `component/common/api/wifi/` | WiFi API |
| `component/common/bluetooth/` | Realtek BLE stack headers |
| `component/common/drivers/wlan/` | WLAN driver |
| `component/common/drivers/usb/` | USB driver |
| `component/common/file_system/` | FAT filesystem, LittleFS, key-value store |
| `component/common/mbed/` | mbed HAL abstraction |
| `component/soc/realtek/amebad/` | SoC-specific: CMSIS, firmware library, peripheral drivers |
| `project/realtek_amebaD_va0_example/` | Reference project config (FreeRTOSConfig.h, platform options) |

## Architecture Notes

- Arduino `setup()`/`loop()` runs inside a FreeRTOS task. WiFi/BLE stacks run in separate RTOS tasks within the precompiled libraries.
- 22+ standard C library functions (`memcpy`, `malloc`, `strcmp`, etc.) are redirected via linker `--wrap` to Realtek's ROM-based or FreeRTOS-heap-based implementations.
- Two printf modes: `Arduino_STD_PRINTF` (standard C `printf` via UART) vs Realtek's `_rtl_printf` (default, space-efficient).
- The build produces a three-part firmware: KM0 boot + KM4 boot + user application image.
