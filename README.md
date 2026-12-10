# Plant Sensor Replacer

Integracja Home Assistant (HACS), która naprawia tanie czujniki glebowe
zgłaszające się jako **czujnik wilgotności powietrza** (`device_class: humidity`)
lub **temperatury powietrza**. Przez to integracja
[Plant](https://github.com/Olen/homeassistant-plant) nie pozwala ich wybrać jako
czujnika wilgotności gleby.

Plant Sensor Replacer tworzy **kopię** wybranego sensora z poprawną klasą
urządzenia. Wartość jest przepisywana na żywo z oryginału, nic nie jest
odpytywane ani zmieniane w samym urządzeniu.

| Typ docelowy        | `device_class` | Jednostka            |
|---------------------|----------------|----------------------|
| Wilgotność gleby    | `moisture`     | `%`                  |
| Temperatura gleby   | `temperature`  | jak w źródle (°C/°F) |
| Natężenie światła   | `illuminance`  | `lx`                 |
| Przewodność gleby   | `conductivity` | `µS/cm`              |

## Instalacja

### HACS (repozytorium niestandardowe)

1. HACS → menu ⋮ → **Custom repositories**.
2. Wklej `https://github.com/mrtajniak/plant-sensor-replace`, kategoria **Integration**.
3. Zainstaluj **Plant Sensor Replacer** i zrestartuj Home Assistant.

### Ręcznie

Skopiuj `custom_components/plant_sensor_replacer` do katalogu
`config/custom_components/` i zrestartuj Home Assistant.

## Użycie

1. **Ustawienia → Urządzenia i usługi → Dodaj integrację → Plant Sensor Replacer**.
2. Wybierz czujnik źródłowy (np. `sensor.monstera_humidity`).
3. Wybierz typ docelowy, zwykle **Wilgotność gleby**.
4. Opcjonalnie:
   - **Podepnij pod urządzenie czujnika źródłowego**: nowa encja pojawi się na
     tym samym urządzeniu co oryginał (domyślnie włączone).
   - **Ukryj oryginalny czujnik**: oryginał zostanie ukryty, żeby nie dublował
     się na dashboardach. Po usunięciu wpisu wraca do widoczności.
5. W integracji Plant wybierz nową encję jako czujnik wilgotności gleby.

Każdy czujnik dodajesz osobno. Ten sam sensor można zamienić na kilka typów
(np. wilgotność i temperatura gleby) jako osobne wpisy.

Czujnik źródłowy i opcje można zmienić później przez **Konfiguruj** przy wpisie
integracji.

## Wymagania

Home Assistant 2024.11 lub nowszy.
