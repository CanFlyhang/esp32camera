# See the build system documentation in IDF programming guide
# for more information about component CMakeLists.txt files.

idf_component_register(
    SRCS main.c
    INCLUDE_DIRS
    PRIV_INCLUDE_DIRS
    REQUIRES esp32-camera esp_http_server esp_wifi esp_netif nvs_flash
    PRIV_REQUIRES
)
