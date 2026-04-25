"""
电教设备报修管理系统 - 主应用入口
"""
import os
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, send_from_directory
from functools import wraps
from datetime import datetime
import uuid
from models import db, User, Equipment, RepairOrder, Evaluation, OperationLog, Role, Status

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'education-repair-system-2024-secret-key'
    # 使用绝对路径避免 SQLite 路径问题
    base_dir = os.path.dirname(os.path.abspath(__file__))
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(base_dir, "instance", "repair_system.db")}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = os.path.join(base_dir, 'static/uploads')
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
    
    # 确保目录存在
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(os.path.join(base_dir, 'instance'), exist_ok=True)
    
    db.init_app(app)
    
    # 创建数据库表
    with app.app_context():
        db.create_all()
    
    # ==================== 装饰器 ====================
    def login_required(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash('请先登录', 'warning')
                return redirect(url_for('login'))
            return f(*args, **kwargs)
        return decorated_function
    
    def role_required(*roles):
        def decorator(f):
            @wraps(f)
            def decorated_function(*args, **kwargs):
                if 'user_role' not in session or session['user_role'] not in roles:
                    flash('权限不足', 'danger')
                    return redirect(url_for('index'))
                return f(*args, **kwargs)
            return decorated_function
        return decorator
    
    def log_operation(action, target_type=None, target_id=None, details=None):
        """记录操作日志"""
        if 'user_id' in session:
            log = OperationLog(
                user_id=session['user_id'],
                action=action,
                target_type=target_type,
                target_id=target_id,
                details=details,
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
    
    # ==================== 路由 ====================
    
    @app.route('/')
    def index():
        if 'user_id' in session:
            if session['user_role'] == Role.ADMIN:
                return redirect(url_for('admin_dashboard'))
            elif session['user_role'] == Role.REPAIRMAN:
                return redirect(url_for('repairman_dashboard'))
            else:
                return redirect(url_for('teacher_dashboard'))
        return render_template('index.html')
    
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if request.method == 'POST':
            username = request.form.get('username')
            password = request.form.get('password')
            
            user = User.query.filter_by(username=username).first()
            if user and user.check_password(password) and user.is_active:
                session['user_id'] = user.id
                session['username'] = user.username
                session['user_role'] = user.role
                session['real_name'] = user.real_name
                
                log_operation('登录', 'user', user.id, f'用户 {user.real_name} 登录系统')
                
                flash('登录成功', 'success')
                if user.role == Role.ADMIN:
                    return redirect(url_for('admin_dashboard'))
                elif user.role == Role.REPAIRMAN:
                    return redirect(url_for('repairman_dashboard'))
                else:
                    return redirect(url_for('teacher_dashboard'))
            else:
                flash('用户名或密码错误', 'danger')
        
        return render_template('login.html')
    
    @app.route('/logout')
    def logout():
        if 'user_id' in session:
            log_operation('登出', 'user', session['user_id'])
        session.clear()
        flash('已退出登录', 'info')
        return redirect(url_for('index'))
    
    # ==================== 教师端功能 ====================
    
    @app.route('/teacher/dashboard')
    @login_required
    @role_required(Role.TEACHER)
    def teacher_dashboard():
        # 获取当前用户的报修单
        orders = RepairOrder.query.filter_by(reporter_id=session['user_id']).order_by(RepairOrder.created_at.desc()).all()
        
        # 统计信息
        total_count = len(orders)
        pending_count = len([o for o in orders if o.status == Status.PENDING])
        processing_count = len([o for o in orders if o.status == Status.PROCESSING])
        completed_count = len([o for o in orders if o.status == Status.COMPLETED])
        
        return render_template('teacher/dashboard.html', 
                             orders=orders,
                             stats={
                                 'total': total_count,
                                 'pending': pending_count,
                                 'processing': processing_count,
                                 'completed': completed_count
                             })
    
    @app.route('/teacher/submit_order', methods=['GET', 'POST'])
    @login_required
    @role_required(Role.TEACHER)
    def submit_order():
        if request.method == 'POST':
            equipment_name = request.form.get('equipment_name')
            location = request.form.get('location')
            fault_description = request.form.get('fault_description')
            fault_type = request.form.get('fault_type')
            contact_person = request.form.get('contact_person')
            contact_phone = request.form.get('contact_phone')
            priority = request.form.get('priority', 'normal')
            
            # 处理照片上传
            photos = []
            files = request.files.getlist('photos')
            for file in files:
                if file and file.filename:
                    filename = f"{uuid.uuid4().hex}_{file.filename}"
                    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                    photos.append(filename)
            
            # 生成报修单号
            order_no = f"RP{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:6].upper()}"
            
            order = RepairOrder(
                order_no=order_no,
                equipment_name=equipment_name,
                location=location,
                fault_description=fault_description,
                fault_type=fault_type,
                contact_person=contact_person or session['real_name'],
                contact_phone=contact_phone,
                reporter_id=session['user_id'],
                priority=priority,
                photos=','.join(photos) if photos else None
            )
            
            db.session.add(order)
            db.session.commit()
            
            log_operation('提交报修单', 'order', order.id, f'提交报修单 {order_no}')
            
            flash('报修单提交成功', 'success')
            return redirect(url_for('teacher_dashboard'))
        
        return render_template('teacher/submit_order.html')
    
    @app.route('/teacher/order/<int:order_id>')
    @login_required
    @role_required(Role.TEACHER)
    def view_order(order_id):
        order = RepairOrder.query.get_or_404(order_id)
        if order.reporter_id != session['user_id']:
            flash('无权查看此报修单', 'danger')
            return redirect(url_for('teacher_dashboard'))
        return render_template('teacher/order_detail.html', order=order)
    
    @app.route('/teacher/evaluate/<int:order_id>', methods=['GET', 'POST'])
    @login_required
    @role_required(Role.TEACHER)
    def evaluate_order(order_id):
        order = RepairOrder.query.get_or_404(order_id)
        if order.reporter_id != session['user_id']:
            flash('无权评价此报修单', 'danger')
            return redirect(url_for('teacher_dashboard'))
        
        if order.status not in [Status.COMPLETED, Status.UNFIXABLE]:
            flash('该报修单尚未完成，无法评价', 'warning')
            return redirect(url_for('view_order', order_id=order_id))
        
        if request.method == 'POST':
            rating = int(request.form.get('rating'))
            comment = request.form.get('comment')
            
            evaluation = Evaluation(
                order_id=order_id,
                user_id=session['user_id'],
                rating=rating,
                comment=comment
            )
            
            order.is_evaluated = True
            db.session.add(evaluation)
            db.session.commit()
            
            log_operation('评价报修单', 'order', order_id, f'评分：{rating}')
            
            flash('评价成功', 'success')
            return redirect(url_for('teacher_dashboard'))
        
        return render_template('teacher/evaluate.html', order=order)
    
    # ==================== 管理员端功能 ====================
    
    @app.route('/admin/dashboard')
    @login_required
    @role_required(Role.ADMIN)
    def admin_dashboard():
        # 统计数据
        total_orders = RepairOrder.query.count()
        pending_orders = RepairOrder.query.filter_by(status=Status.PENDING).count()
        processing_orders = RepairOrder.query.filter_by(status=Status.PROCESSING).count()
        completed_orders = RepairOrder.query.filter_by(status=Status.COMPLETED).count()
        unfixable_orders = RepairOrder.query.filter_by(status=Status.UNFIXABLE).count()
        
        total_equipment = Equipment.query.count()
        total_users = User.query.count()
        
        # 最近的报修单
        recent_orders = RepairOrder.query.order_by(RepairOrder.created_at.desc()).limit(10).all()
        
        # 故障类型统计
        fault_types = db.session.query(
            RepairOrder.fault_type, 
            db.func.count(RepairOrder.id)
        ).group_by(RepairOrder.fault_type).all()
        
        return render_template('admin/dashboard.html',
                             stats={
                                 'total_orders': total_orders,
                                 'pending_orders': pending_orders,
                                 'processing_orders': processing_orders,
                                 'completed_orders': completed_orders,
                                 'unfixable_orders': unfixable_orders,
                                 'total_equipment': total_equipment,
                                 'total_users': total_users
                             },
                             recent_orders=recent_orders,
                             fault_types=fault_types)
    
    @app.route('/admin/orders')
    @login_required
    @role_required(Role.ADMIN)
    def admin_orders():
        status_filter = request.args.get('status', '')
        search = request.args.get('search', '')
        
        query = RepairOrder.query
        
        if status_filter:
            query = query.filter_by(status=status_filter)
        
        if search:
            query = query.filter(
                (RepairOrder.order_no.contains(search)) |
                (RepairOrder.equipment_name.contains(search)) |
                (RepairOrder.location.contains(search)) |
                (RepairOrder.contact_person.contains(search))
            )
        
        orders = query.order_by(RepairOrder.created_at.desc()).all()
        repairmen = User.query.filter_by(role=Role.REPAIRMAN, is_active=True).all()
        
        return render_template('admin/orders.html', 
                             orders=orders, 
                             repairmen=repairmen,
                             current_status=status_filter,
                             search=search)
    
    @app.route('/admin/order/<int:order_id>/assign', methods=['POST'])
    @login_required
    @role_required(Role.ADMIN)
    def assign_order(order_id):
        order = RepairOrder.query.get_or_404(order_id)
        repairman_id = request.form.get('repairman_id')
        
        if not repairman_id:
            flash('请选择维修人员', 'warning')
            return redirect(url_for('admin_orders'))
        
        repairman = User.query.get(repairman_id)
        if not repairman or repairman.role != Role.REPAIRMAN:
            flash('无效的维修人员', 'danger')
            return redirect(url_for('admin_orders'))
        
        order.repairman_id = repairman_id
        order.status = Status.PROCESSING
        order.accept_time = datetime.now()
        
        db.session.commit()
        
        log_operation('分配报修单', 'order', order_id, f'分配给 {repairman.real_name}')
        
        flash('报修单分配成功', 'success')
        return redirect(url_for('admin_orders'))
    
    @app.route('/admin/order/<int:order_id>/update_status', methods=['POST'])
    @login_required
    @role_required(Role.ADMIN)
    def update_order_status(order_id):
        order = RepairOrder.query.get_or_404(order_id)
        new_status = request.form.get('status')
        
        if new_status not in [Status.PENDING, Status.PROCESSING, Status.COMPLETED, Status.UNFIXABLE]:
            flash('无效的状态', 'danger')
            return redirect(url_for('admin_orders'))
        
        old_status = order.status
        order.status = new_status
        
        if new_status == Status.COMPLETED or new_status == Status.UNFIXABLE:
            order.complete_time = datetime.now()
        
        db.session.commit()
        
        log_operation('更新报修单状态', 'order', order_id, f'从 {old_status} 变为 {new_status}')
        
        flash('状态更新成功', 'success')
        return redirect(url_for('admin_orders'))
    
    @app.route('/admin/equipments')
    @login_required
    @role_required(Role.ADMIN)
    def admin_equipments():
        equipments = Equipment.query.order_by(Equipment.created_at.desc()).all()
        return render_template('admin/equipments.html', equipments=equipments)
    
    @app.route('/admin/equipment/add', methods=['GET', 'POST'])
    @login_required
    @role_required(Role.ADMIN)
    def add_equipment():
        if request.method == 'POST':
            equipment = Equipment(
                equipment_name=request.form.get('equipment_name'),
                equipment_type=request.form.get('equipment_type'),
                location=request.form.get('location'),
                model=request.form.get('model'),
                serial_number=request.form.get('serial_number'),
                purchase_date=datetime.strptime(request.form.get('purchase_date'), '%Y-%m-%d').date() if request.form.get('purchase_date') else None,
                warranty_period=int(request.form.get('warranty_period')) if request.form.get('warranty_period') else None,
                remarks=request.form.get('remarks')
            )
            
            db.session.add(equipment)
            db.session.commit()
            
            log_operation('添加设备', 'equipment', equipment.id, f'添加设备 {equipment.equipment_name}')
            
            flash('设备添加成功', 'success')
            return redirect(url_for('admin_equipments'))
        
        return render_template('admin/equipment_form.html', equipment=None)
    
    @app.route('/admin/equipment/<int:equipment_id>/edit', methods=['GET', 'POST'])
    @login_required
    @role_required(Role.ADMIN)
    def edit_equipment(equipment_id):
        equipment = Equipment.query.get_or_404(equipment_id)
        
        if request.method == 'POST':
            equipment.equipment_name = request.form.get('equipment_name')
            equipment.equipment_type = request.form.get('equipment_type')
            equipment.location = request.form.get('location')
            equipment.model = request.form.get('model')
            equipment.serial_number = request.form.get('serial_number')
            equipment.purchase_date = datetime.strptime(request.form.get('purchase_date'), '%Y-%m-%d').date() if request.form.get('purchase_date') else None
            equipment.warranty_period = int(request.form.get('warranty_period')) if request.form.get('warranty_period') else None
            equipment.status = request.form.get('status')
            equipment.remarks = request.form.get('remarks')
            
            db.session.commit()
            
            log_operation('编辑设备', 'equipment', equipment_id, f'编辑设备 {equipment.equipment_name}')
            
            flash('设备更新成功', 'success')
            return redirect(url_for('admin_equipments'))
        
        return render_template('admin/equipment_form.html', equipment=equipment)
    
    @app.route('/admin/users')
    @login_required
    @role_required(Role.ADMIN)
    def admin_users():
        users = User.query.order_by(User.created_at.desc()).all()
        return render_template('admin/users.html', users=users)
    
    @app.route('/admin/user/add', methods=['GET', 'POST'])
    @login_required
    @role_required(Role.ADMIN)
    def add_user():
        if request.method == 'POST':
            username = request.form.get('username')
            
            # 检查用户名是否已存在
            if User.query.filter_by(username=username).first():
                flash('用户名已存在', 'danger')
                return redirect(url_for('add_user'))
            
            user = User(
                username=username,
                real_name=request.form.get('real_name'),
                role=request.form.get('role'),
                phone=request.form.get('phone'),
                email=request.form.get('email'),
                department=request.form.get('department')
            )
            user.set_password(request.form.get('password'))
            
            db.session.add(user)
            db.session.commit()
            
            log_operation('添加用户', 'user', user.id, f'添加用户 {user.real_name}')
            
            flash('用户添加成功', 'success')
            return redirect(url_for('admin_users'))
        
        return render_template('admin/user_form.html', user=None)
    
    @app.route('/admin/logs')
    @login_required
    @role_required(Role.ADMIN)
    def admin_logs():
        logs = OperationLog.query.order_by(OperationLog.created_at.desc()).limit(100).all()
        return render_template('admin/logs.html', logs=logs)
    
    @app.route('/admin/export')
    @login_required
    @role_required(Role.ADMIN)
    def export_orders():
        """导出报修记录为CSV"""
        from io import StringIO
        import csv
        
        orders = RepairOrder.query.order_by(RepairOrder.created_at.desc()).all()
        
        output = StringIO()
        writer = csv.writer(output)
        
        # 写入表头
        writer.writerow([
            '报修单号', '设备名称', '位置', '故障描述', '故障类型',
            '联系人', '联系电话', '报修人', '维修人员', '状态',
            '优先级', '报修时间', '完成时间', '维修结果', '费用'
        ])
        
        # 写入数据
        for order in orders:
            writer.writerow([
                order.order_no,
                order.equipment_name,
                order.location,
                order.fault_description,
                order.fault_type,
                order.contact_person,
                order.contact_phone,
                order.reporter.real_name if order.reporter else '',
                order.repairman.real_name if order.repairman else '',
                order.status,
                order.priority,
                order.report_time.strftime('%Y-%m-%d %H:%M:%S') if order.report_time else '',
                order.complete_time.strftime('%Y-%m-%d %H:%M:%S') if order.complete_time else '',
                order.repair_result,
                order.cost
            ])
        
        output.seek(0)
        
        from flask import make_response
        response = make_response(output.getvalue())
        response.headers['Content-Type'] = 'text/csv'
        response.headers['Content-Disposition'] = f'attachment; filename=repair_orders_{datetime.now().strftime("%Y%m%d")}.csv'
        
        log_operation('导出报修记录', None, None, '导出 CSV')
        
        return response
    
    # ==================== 维修人员端功能 ====================
    
    @app.route('/repairman/dashboard')
    @login_required
    @role_required(Role.REPAIRMAN)
    def repairman_dashboard():
        # 获取分配给当前维修人员的报修单
        my_orders = RepairOrder.query.filter_by(repairman_id=session['user_id']).order_by(RepairOrder.created_at.desc()).all()
        
        # 统计
        total_count = len(my_orders)
        pending_count = len([o for o in my_orders if o.status == Status.PENDING])
        processing_count = len([o for o in my_orders if o.status == Status.PROCESSING])
        completed_count = len([o for o in my_orders if o.status == Status.COMPLETED])
        
        return render_template('repairman/dashboard.html',
                             orders=my_orders,
                             stats={
                                 'total': total_count,
                                 'pending': pending_count,
                                 'processing': processing_count,
                                 'completed': completed_count
                             })
    
    @app.route('/repairman/order/<int:order_id>')
    @login_required
    @role_required(Role.REPAIRMAN)
    def repairman_view_order(order_id):
        order = RepairOrder.query.get_or_404(order_id)
        if order.repairman_id != session['user_id']:
            flash('无权查看此报修单', 'danger')
            return redirect(url_for('repairman_dashboard'))
        return render_template('repairman/order_detail.html', order=order)
    
    @app.route('/repairman/order/<int:order_id>/accept', methods=['POST'])
    @login_required
    @role_required(Role.REPAIRMAN)
    def accept_order(order_id):
        order = RepairOrder.query.get_or_404(order_id)
        
        if order.repairman_id != session['user_id']:
            flash('无权操作此报修单', 'danger')
            return redirect(url_for('repairman_dashboard'))
        
        order.status = Status.PROCESSING
        order.accept_time = datetime.now()
        
        db.session.commit()
        
        log_operation('接单', 'order', order_id, '维修人员接单')
        
        flash('已接单', 'success')
        return redirect(url_for('repairman_view_order', order_id=order_id))
    
    @app.route('/repairman/order/<int:order_id>/complete', methods=['GET', 'POST'])
    @login_required
    @role_required(Role.REPAIRMAN)
    def complete_order(order_id):
        order = RepairOrder.query.get_or_404(order_id)
        
        if order.repairman_id != session['user_id']:
            flash('无权操作此报修单', 'danger')
            return redirect(url_for('repairman_dashboard'))
        
        if request.method == 'POST':
            repair_result = request.form.get('repair_result')
            repair_notes = request.form.get('repair_notes')
            parts_used = request.form.get('parts_used')
            cost = float(request.form.get('cost')) if request.form.get('cost') else 0
            status = request.form.get('status')
            
            order.repair_result = repair_result
            order.repair_notes = repair_notes
            order.parts_used = parts_used
            order.cost = cost
            order.status = status
            order.complete_time = datetime.now()
            
            # 更新设备状态
            if order.equipment_id:
                equipment = Equipment.query.get(order.equipment_id)
                if equipment:
                    equipment.status = 'normal' if status == Status.COMPLETED else 'broken'
            
            db.session.commit()
            
            log_operation('完成维修', 'order', order_id, f'维修状态：{status}')
            
            flash('维修完成', 'success')
            return redirect(url_for('repairman_dashboard'))
        
        return render_template('repairman/complete_order.html', order=order)
    
    @app.route('/repairman/order/<int:order_id>/print')
    @login_required
    @role_required(Role.REPAIRMAN)
    def print_order(order_id):
        order = RepairOrder.query.get_or_404(order_id)
        return render_template('repairman/print_order.html', order=order)
    
    # ==================== API 接口 ====================
    
    @app.route('/api/order/<int:order_id>/status', methods=['GET'])
    @login_required
    def get_order_status(order_id):
        order = RepairOrder.query.get_or_404(order_id)
        return jsonify(order.to_dict())
    
    # ==================== 错误处理 ====================
    
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('errors/500.html'), 500
    
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
