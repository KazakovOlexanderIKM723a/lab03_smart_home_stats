import csv
import json
import configparser
import os
import stats_utils as su


THRESHOLDS = {
    "temperature": 7,     
    "humidity": 20,       
    "pressure": 5000      
}

def read_csv(filename: str) -> dict:
    """Зчитує дані з CSV і повертає словник з показниками."""
    if not os.path.exists(filename):
        raise FileNotFoundError(f"Файл {filename} не знайдено!")

    data = {"temperature": {}, "humidity": {}, "pressure": {}}
    
    with open(filename, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            timestamp = row["timestamp"]
            
            data["temperature"][timestamp] = float(row["temperature"])
            data["humidity"][timestamp] = float(row["humidity"])
            data["pressure"][timestamp] = float(row["pressure"])
    return data

def read_config(filename: str) -> dict:
    """Зчитує файл конфігурації INI."""
    if not os.path.exists(filename):
        print(f"Увага: Файл конфігурації {filename} не знайдено. Будуть використані налаштування за замовчуванням.")
        return {}

    config = configparser.ConfigParser()
    config.read(filename, encoding='utf-8')
    settings = {}
    for section in config.sections():
        
        stats_list = [x.strip() for x in config[section]["stats"].split(",")]
        settings[section] = stats_list
    return settings

def main():
    print("=== Статистика розумного будинку ===")
    
    
    input_filename = input("Введіть назву CSV файлу (за замовчуванням 'data.csv'): ").strip()
    if not input_filename:
        input_filename = "data.csv"

    try:
        
        data = read_csv(input_filename)
        print(f"Дані успішно зчитано з файлу: {input_filename}")
        
        
        config = read_config("config.ini")
        
        results = {}

        
        for param, values_dict in data.items():
            timestamps = list(values_dict.keys())
            values = list(values_dict.values())
            results[param] = {}

            
            su.print_table(param, values_dict)

            
            if param in config:
                stats_to_calc = config[param]
                
                if "average" in stats_to_calc:
                    results[param]["average"] = su.get_average(values)
                if "min" in stats_to_calc:
                    results[param]["min"] = su.get_min(values)
                if "max" in stats_to_calc:
                    results[param]["max"] = su.get_max(values)
                if "median" in stats_to_calc:
                    results[param]["median"] = su.get_median(values)
                if "jumps" in stats_to_calc:
                    results[param]["jumps"] = su.detect_jumps(values, timestamps, THRESHOLDS.get(param, 0))

        
        output_file = "results.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=4)

        print(f"\nОбчислення завершено. Результати збережено у файлі '{output_file}'")
        
        
        print("\nКороткий звіт:")
        print(json.dumps(results, indent=4, ensure_ascii=False))

    except FileNotFoundError as e:
        print(f"Помилка: {e}")
    except ValueError as e:
        print(f"Помилка даних у файлі: {e}")
    except Exception as e:
        print(f"Виникла неочікувана помилка: {e}")

if __name__ == "__main__":
    main()