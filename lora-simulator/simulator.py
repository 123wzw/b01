import requests
import time
import random
import threading
from datetime import datetime

API_URL = 'http://localhost:5000/api/v1'

GATEWAY_ID = 'lora-gateway-001'

SENSORS = [
    {'id': 'sensor-001', 'type': 'temperature', 'name': '温度传感器1'},
    {'id': 'sensor-002', 'type': 'temperature', 'name': '温度传感器2'},
    {'id': 'sensor-003', 'type': 'humidity', 'name': '湿度传感器1'},
    {'id': 'sensor-004', 'type': 'humidity', 'name': '湿度传感器2'},
    {'id': 'sensor-005', 'type': 'light', 'name': '光照传感器1'},
]

current_sensor_interval = 60
current_report_interval = 60

def get_gateway_config():
    global current_sensor_interval, current_report_interval
    try:
        response = requests.get(f'{API_URL}/gateway/config', 
                                params={'gateway_id': GATEWAY_ID},
                                timeout=10)
        if response.status_code == 200:
            config = response.json()
            new_sensor_interval = config.get('sensor_interval', 60)
            new_report_interval = config.get('report_interval', 60)
            
            if new_sensor_interval != current_sensor_interval:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] 传感器上报间隔更新: {current_sensor_interval}s -> {new_sensor_interval}s")
                current_sensor_interval = new_sensor_interval
            
            if new_report_interval != current_report_interval:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] 网关心跳间隔更新: {current_report_interval}s -> {new_report_interval}s")
                current_report_interval = new_report_interval
                
    except Exception as e:
        print(f"[{datetime.now().strftime('%H:%M:%S')}] 获取网关配置失败: {str(e)}")

def generate_sensor_value(sensor_type):
    if sensor_type == 'temperature':
        return round(random.uniform(20.0, 35.0), 2)
    elif sensor_type == 'humidity':
        return round(random.uniform(40.0, 80.0), 2)
    elif sensor_type == 'light':
        return round(random.uniform(1000.0, 10000.0), 2)
    return 0.0

def send_sensor_data(sensor):
    global current_sensor_interval
    while True:
        try:
            value = generate_sensor_value(sensor['type'])
            
            data = {
                'sensor_id': str(sensor['id']),
                'data_type': str(sensor['type']),
                'value': float(value)
            }
            
            response = requests.post(f'{API_URL}/sensor/data', json=data, timeout=10)
            
            if response.status_code == 201:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] {sensor['name']} ({sensor['id']}) - {sensor['type']}: {value} ✓")
            else:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] {sensor['name']} 发送失败: {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] {sensor['name']} 错误: {str(e)}")
        
        time.sleep(current_sensor_interval)

def update_gateway_status():
    global current_report_interval
    while True:
        try:
            data = {
                'gateway_id': str(GATEWAY_ID),
                'is_online': True,
                'sensors_count': len(SENSORS)
            }
            
            response = requests.post(f'{API_URL}/gateway/status', json=data, timeout=10)
            
            if response.status_code == 200:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] 网关 {GATEWAY_ID} 心跳更新 ✓")
            else:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] 网关心跳更新失败: {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] 网关错误: {str(e)}")
        
        time.sleep(current_report_interval)

def config_monitor():
    global current_sensor_interval, current_report_interval
    while True:
        get_gateway_config()
        time.sleep(10)

def main():
    print("=" * 60)
    print("LoRa 温室传感器模拟程序启动")
    print("=" * 60)
    print(f"网关 ID: {GATEWAY_ID}")
    print(f"传感器数量: {len(SENSORS)}")
    print(f"API 地址: {API_URL}")
    print("=" * 60)
    print()
    
    get_gateway_config()
    
    threads = []
    
    config_thread = threading.Thread(target=config_monitor, daemon=True)
    config_thread.start()
    threads.append(config_thread)
    
    gateway_thread = threading.Thread(target=update_gateway_status, daemon=True)
    gateway_thread.start()
    threads.append(gateway_thread)
    
    for sensor in SENSORS:
        thread = threading.Thread(target=send_sensor_data, args=(sensor,), daemon=True)
        thread.start()
        threads.append(thread)
        time.sleep(0.5)
    
    print()
    print(f"所有 {len(SENSORS)} 个传感器已启动")
    print(f"传感器上报间隔: {current_sensor_interval}秒")
    print(f"网关心跳间隔: {current_report_interval}秒")
    print("按 Ctrl+C 退出程序")
    print()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print()
        print("程序退出...")

if __name__ == '__main__':
    main()
