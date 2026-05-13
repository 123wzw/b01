from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime, timedelta
from models import db, SensorData, GatewayStatus, GatewayConfig
import os

app = Flask(__name__)
CORS(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///greenhouse.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

def generate_historical_data():
    """生成历史测试数据"""
    now = datetime.now()
    sensor_ids = ['sensor-001', 'sensor-002', 'sensor-003', 'sensor-004', 'sensor-005']
    data_types = {
        'sensor-001': ('temperature', 20, 35),
        'sensor-002': ('temperature', 20, 35),
        'sensor-003': ('humidity', 40, 80),
        'sensor-004': ('humidity', 40, 80),
        'sensor-005': ('light', 1000, 10000)
    }
    
    import random
    historical_data = []
    
    for hours_ago in range(7*24, 0, -1):
        timestamp = now - timedelta(hours=hours_ago)
        for sensor_id in sensor_ids:
            data_type, min_val, max_val = data_types[sensor_id]
            value = random.uniform(min_val, max_val)
            historical_data.append(SensorData(
                sensor_id=sensor_id,
                data_type=data_type,
                value=value,
                timestamp=timestamp
            ))
    
    db.session.bulk_save_objects(historical_data)
    db.session.commit()
    print(f"生成了 {len(historical_data)} 条历史测试数据")

def init_db():
    try:
        with app.app_context():
            db.create_all()
            print("数据库表创建成功")
            
            if GatewayStatus.query.count() == 0:
                default_gateway = GatewayStatus(
                    gateway_id='lora-gateway-001',
                    is_online=True,
                    last_seen=datetime.now(),
                    sensors_count=5
                )
                db.session.add(default_gateway)
                db.session.commit()
                print("默认网关数据已创建")
            
            if GatewayConfig.query.count() == 0:
                default_config = GatewayConfig(
                    gateway_id='lora-gateway-001',
                    report_interval=60,
                    sensor_interval=60
                )
                db.session.add(default_config)
                db.session.commit()
                print("默认网关配置已创建")
                
            if SensorData.query.count() == 0:
                initial_data = [
                    SensorData(sensor_id='sensor-001', data_type='temperature', value=25.5, timestamp=datetime.now()),
                    SensorData(sensor_id='sensor-003', data_type='humidity', value=65.2, timestamp=datetime.now()),
                    SensorData(sensor_id='sensor-005', data_type='light', value=5200.0, timestamp=datetime.now())
                ]
                db.session.bulk_save_objects(initial_data)
                db.session.commit()
                print("初始传感器数据已创建")
                
                generate_historical_data()
                
    except Exception as e:
        print(f"数据库初始化错误: {str(e)}")

@app.route('/api/v1/sensor/data', methods=['POST'])
def receive_sensor_data():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        required_fields = ['sensor_id', 'data_type', 'value']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing field: {field}'}), 400
        
        sensor_data = SensorData(
            sensor_id=str(data['sensor_id']),
            data_type=str(data['data_type']),
            value=float(data['value']),
            timestamp=datetime.now()
        )
        
        db.session.add(sensor_data)
        db.session.commit()
        
        return jsonify({'message': 'Data received successfully', 'id': sensor_data.id}), 201
    
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Error receiving sensor data: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/v1/sensor/data', methods=['GET'])
def get_sensor_data():
    try:
        limit = request.args.get('limit', 100, type=int)
        sensor_id = request.args.get('sensor_id', type=str)
        data_type = request.args.get('data_type', type=str)
        
        query = SensorData.query
        
        if sensor_id:
            query = query.filter_by(sensor_id=sensor_id)
        if data_type:
            query = query.filter_by(data_type=data_type)
        
        sensor_data = query.order_by(SensorData.timestamp.desc()).limit(limit).all()
        result = [d.to_dict() for d in sensor_data]
        
        return jsonify(result), 200
    
    except Exception as e:
        app.logger.error(f"Error getting sensor data: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/v1/sensor/latest', methods=['GET'])
def get_latest_sensor_data():
    try:
        data_types = ['temperature', 'humidity', 'light']
        result = {}
        
        for dt in data_types:
            latest = SensorData.query.filter_by(data_type=dt).order_by(SensorData.timestamp.desc()).first()
            if latest:
                result[dt] = {
                    'value': latest.value,
                    'sensor_id': latest.sensor_id,
                    'timestamp': latest.timestamp.isoformat() if latest.timestamp else None
                }
            else:
                result[dt] = {
                    'value': None,
                    'sensor_id': None,
                    'timestamp': None
                }
        
        return jsonify(result), 200
    
    except Exception as e:
        app.logger.error(f"Error getting latest sensor data: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/v1/sensor/history', methods=['GET'])
def get_sensor_history():
    try:
        sensor_id = request.args.get('sensor_id', type=str)
        data_type = request.args.get('data_type', type=str)
        time_range = request.args.get('time_range', '24h', type=str)
        
        now = datetime.now()
        start_time = None
        
        if time_range == '24h':
            start_time = now - timedelta(hours=24)
        elif time_range == '7d':
            start_time = now - timedelta(days=7)
        elif time_range == '30d':
            start_time = now - timedelta(days=30)
        else:
            start_time = now - timedelta(hours=24)
        
        query = SensorData.query.filter(SensorData.timestamp >= start_time)
        
        if sensor_id:
            query = query.filter_by(sensor_id=sensor_id)
        if data_type:
            query = query.filter_by(data_type=data_type)
        
        sensor_data = query.order_by(SensorData.timestamp.asc()).all()
        result = [d.to_dict() for d in sensor_data]
        
        aggregated_data = {}
        if not sensor_id:
            for dt in ['temperature', 'humidity', 'light']:
                type_data = [d for d in result if d['data_type'] == dt]
                aggregated_data[dt] = type_data
        
        response = {
            'data': result,
            'aggregated': aggregated_data if aggregated_data else None,
            'time_range': time_range,
            'count': len(result)
        }
        
        return jsonify(response), 200
    
    except Exception as e:
        app.logger.error(f"Error getting sensor history: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/v1/gateway/status', methods=['POST'])
def update_gateway_status():
    try:
        data = request.get_json()
        
        if not data or 'gateway_id' not in data:
            return jsonify({'error': 'Missing gateway_id'}), 400
        
        gateway = GatewayStatus.query.filter_by(gateway_id=str(data['gateway_id'])).first()
        
        is_online_val = data.get('is_online', True)
        if isinstance(is_online_val, str):
            is_online_val = is_online_val.lower() in ['true', '1', 'yes']
        
        if gateway:
            gateway.is_online = is_online_val
            gateway.last_seen = datetime.now()
            gateway.sensors_count = int(data.get('sensors_count', 0))
        else:
            gateway = GatewayStatus(
                gateway_id=str(data['gateway_id']),
                is_online=is_online_val,
                last_seen=datetime.now(),
                sensors_count=int(data.get('sensors_count', 0))
            )
            db.session.add(gateway)
        
        db.session.commit()
        
        return jsonify({'message': 'Gateway status updated'}), 200
    
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Error updating gateway status: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/v1/gateway/status', methods=['GET'])
def get_gateway_status():
    try:
        gateways = GatewayStatus.query.all()
        result = [g.to_dict() for g in gateways]
        return jsonify(result), 200
    
    except Exception as e:
        app.logger.error(f"Error getting gateway status: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/v1/gateway/config', methods=['GET'])
def get_gateway_config():
    try:
        gateway_id = request.args.get('gateway_id', 'lora-gateway-001', type=str)
        config = GatewayConfig.query.filter_by(gateway_id=gateway_id).first()
        
        if config:
            return jsonify(config.to_dict()), 200
        else:
            return jsonify({'error': 'Config not found'}), 404
    
    except Exception as e:
        app.logger.error(f"Error getting gateway config: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/v1/gateway/config', methods=['POST', 'PUT'])
def update_gateway_config():
    try:
        data = request.get_json()
        
        if not data or 'gateway_id' not in data:
            return jsonify({'error': 'Missing gateway_id'}), 400
        
        gateway_id = str(data['gateway_id'])
        config = GatewayConfig.query.filter_by(gateway_id=gateway_id).first()
        
        if config:
            if 'report_interval' in data:
                config.report_interval = int(data['report_interval'])
            if 'sensor_interval' in data:
                config.sensor_interval = int(data['sensor_interval'])
            config.updated_at = datetime.now()
        else:
            config = GatewayConfig(
                gateway_id=gateway_id,
                report_interval=int(data.get('report_interval', 60)),
                sensor_interval=int(data.get('sensor_interval', 60))
            )
            db.session.add(config)
        
        db.session.commit()
        
        return jsonify({
            'message': 'Gateway config updated',
            'config': config.to_dict()
        }), 200
    
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Error updating gateway config: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/v1/gateway/config/all', methods=['GET'])
def get_all_gateway_configs():
    try:
        configs = GatewayConfig.query.all()
        result = [c.to_dict() for c in configs]
        return jsonify(result), 200
    
    except Exception as e:
        app.logger.error(f"Error getting all gateway configs: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/v1/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'ok', 'message': 'API is running'}), 200

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)
