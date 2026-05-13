from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class SensorData(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sensor_id = db.Column(db.String(50), nullable=False, index=True)
    data_type = db.Column(db.String(20), nullable=False, index=True)
    value = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.now, index=True)

    def to_dict(self):
        return {
            'id': self.id,
            'sensor_id': self.sensor_id,
            'data_type': self.data_type,
            'value': self.value,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }

    def __repr__(self):
        return f'<SensorData {self.sensor_id} {self.data_type} {self.value}>'

class GatewayStatus(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    gateway_id = db.Column(db.String(50), nullable=False, unique=True, index=True)
    is_online = db.Column(db.Boolean, default=True)
    last_seen = db.Column(db.DateTime, nullable=False, default=datetime.now)
    sensors_count = db.Column(db.Integer, default=0)

    def to_dict(self):
        return {
            'gateway_id': self.gateway_id,
            'is_online': self.is_online,
            'last_seen': self.last_seen.isoformat() if self.last_seen else None,
            'sensors_count': self.sensors_count
        }

    def __repr__(self):
        return f'<GatewayStatus {self.gateway_id} {self.is_online}>'

class GatewayConfig(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    gateway_id = db.Column(db.String(50), nullable=False, unique=True, index=True)
    report_interval = db.Column(db.Integer, default=60)
    sensor_interval = db.Column(db.Integer, default=60)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.now, onupdate=datetime.now)

    def to_dict(self):
        return {
            'gateway_id': self.gateway_id,
            'report_interval': self.report_interval,
            'sensor_interval': self.sensor_interval,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f'<GatewayConfig {self.gateway_id} interval={self.sensor_interval}s>'
