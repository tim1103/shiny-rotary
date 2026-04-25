"""
电教设备报修管理系统 - 数据库模型定义
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

# 角色枚举
class Role:
    TEACHER = 'teacher'      # 教师
    ADMIN = 'admin'          # 管理员
    REPAIRMAN = 'repairman'  # 维修人员

# 报修单状态枚举
class Status:
    PENDING = 'pending'        # 待处理
    PROCESSING = 'processing'  # 维修中
    COMPLETED = 'completed'    # 已完成
    UNFIXABLE = 'unfixable'    # 无法修复

class User(db.Model):
    """用户表"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    real_name = db.Column(db.String(50), nullable=False)
    role = db.Column(db.String(20), nullable=False, index=True)  # teacher, admin, repairman
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    department = db.Column(db.String(100))  # 所属部门
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    # 关联
    repair_orders = db.relationship('RepairOrder', backref='reporter', lazy='dynamic', foreign_keys='RepairOrder.reporter_id')
    assigned_orders = db.relationship('RepairOrder', backref='repairman', lazy='dynamic', foreign_keys='RepairOrder.repairman_id')
    evaluations = db.relationship('Evaluation', backref='user', lazy='dynamic')
    operation_logs = db.relationship('OperationLog', backref='operator', lazy='dynamic')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'real_name': self.real_name,
            'role': self.role,
            'phone': self.phone,
            'email': self.email,
            'department': self.department,
            'is_active': self.is_active,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }

class Equipment(db.Model):
    """设备台账表"""
    __tablename__ = 'equipments'
    
    id = db.Column(db.Integer, primary_key=True)
    equipment_name = db.Column(db.String(100), nullable=False)  # 设备名称
    equipment_type = db.Column(db.String(50))  # 设备类型
    location = db.Column(db.String(200))  # 位置
    model = db.Column(db.String(100))  # 型号
    serial_number = db.Column(db.String(100), unique=True)  # 序列号
    purchase_date = db.Column(db.Date)  # 购买日期
    warranty_period = db.Column(db.Integer)  # 保修期（月）
    status = db.Column(db.String(20), default='normal')  # normal, broken, repairing, scrapped
    remarks = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    # 关联
    repair_orders = db.relationship('RepairOrder', backref='equipment', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'equipment_name': self.equipment_name,
            'equipment_type': self.equipment_type,
            'location': self.location,
            'model': self.model,
            'serial_number': self.serial_number,
            'purchase_date': self.purchase_date.strftime('%Y-%m-%d') if self.purchase_date else None,
            'warranty_period': self.warranty_period,
            'status': self.status,
            'remarks': self.remarks,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else None
        }

class RepairOrder(db.Model):
    """报修单表"""
    __tablename__ = 'repair_orders'
    
    id = db.Column(db.Integer, primary_key=True)
    order_no = db.Column(db.String(50), unique=True, nullable=False, index=True)  # 报修单号
    equipment_id = db.Column(db.Integer, db.ForeignKey('equipments.id'))  # 设备ID（可选）
    equipment_name = db.Column(db.String(100), nullable=False)  # 设备名称（手动填写时使用）
    location = db.Column(db.String(200), nullable=False)  # 故障位置
    fault_description = db.Column(db.Text, nullable=False)  # 故障描述
    fault_type = db.Column(db.String(50))  # 故障类型
    contact_person = db.Column(db.String(50), nullable=False)  # 联系人
    contact_phone = db.Column(db.String(20))  # 联系电话
    reporter_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)  # 报修人
    repairman_id = db.Column(db.Integer, db.ForeignKey('users.id'))  # 维修人员
    status = db.Column(db.String(20), default=Status.PENDING, index=True)  # 状态
    priority = db.Column(db.String(20), default='normal')  # 优先级：low, normal, high, urgent
    photos = db.Column(db.Text)  # 照片路径，多个用逗号分隔
    report_time = db.Column(db.DateTime, default=datetime.now, nullable=False)  # 报修时间
    accept_time = db.Column(db.DateTime)  # 接单时间
    start_time = db.Column(db.DateTime)  # 开始维修时间
    complete_time = db.Column(db.DateTime)  # 完成时间
    repair_result = db.Column(db.Text)  # 维修结果
    repair_notes = db.Column(db.Text)  # 维修备注
    parts_used = db.Column(db.Text)  # 使用配件
    cost = db.Column(db.Float, default=0)  # 维修费用
    is_evaluated = db.Column(db.Boolean, default=False)  # 是否已评价
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    # 关联
    evaluation = db.relationship('Evaluation', backref='repair_order', uselist=False)
    operation_logs = db.relationship('OperationLog', backref='repair_order', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'order_no': self.order_no,
            'equipment_id': self.equipment_id,
            'equipment_name': self.equipment_name,
            'location': self.location,
            'fault_description': self.fault_description,
            'fault_type': self.fault_type,
            'contact_person': self.contact_person,
            'contact_phone': self.contact_phone,
            'reporter_id': self.reporter_id,
            'reporter_name': self.reporter.real_name if self.reporter else None,
            'repairman_id': self.repairman_id,
            'repairman_name': self.repairman.real_name if self.repairman else None,
            'status': self.status,
            'priority': self.priority,
            'photos': self.photos.split(',') if self.photos else [],
            'report_time': self.report_time.strftime('%Y-%m-%d %H:%M:%S') if self.report_time else None,
            'accept_time': self.accept_time.strftime('%Y-%m-%d %H:%M:%S') if self.accept_time else None,
            'start_time': self.start_time.strftime('%Y-%m-%d %H:%M:%S') if self.start_time else None,
            'complete_time': self.complete_time.strftime('%Y-%m-%d %H:%M:%S') if self.complete_time else None,
            'repair_result': self.repair_result,
            'repair_notes': self.repair_notes,
            'parts_used': self.parts_used,
            'cost': self.cost,
            'is_evaluated': self.is_evaluated,
            'evaluation': self.evaluation.to_dict() if self.evaluation else None,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else None
        }

class Evaluation(db.Model):
    """评价表"""
    __tablename__ = 'evaluations'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('repair_orders.id'), unique=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)  # 评价人
    rating = db.Column(db.Integer, nullable=False)  # 评分 1-5
    comment = db.Column(db.Text)  # 评价内容
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'order_id': self.order_id,
            'user_id': self.user_id,
            'rating': self.rating,
            'comment': self.comment,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }

class OperationLog(db.Model):
    """操作日志表"""
    __tablename__ = 'operation_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))  # 操作人
    action = db.Column(db.String(100), nullable=False)  # 操作动作
    target_type = db.Column(db.String(50))  # 目标类型：order, equipment, user
    target_id = db.Column(db.Integer)  # 目标ID
    order_id = db.Column(db.Integer, db.ForeignKey('repair_orders.id'))  # 关联报修单
    details = db.Column(db.Text)  # 操作详情
    ip_address = db.Column(db.String(50))  # IP地址
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'operator_name': self.operator.real_name if self.operator else None,
            'action': self.action,
            'target_type': self.target_type,
            'target_id': self.target_id,
            'details': self.details,
            'ip_address': self.ip_address,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }
