"""
电教设备报修管理系统 - 测试数据生成脚本
运行此脚本将生成完整的测试数据，包括用户、设备、报修单等
"""
import sys
import os
from datetime import datetime, timedelta
import random

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from models import db, User, Equipment, RepairOrder, Evaluation, OperationLog, Role, Status

def generate_test_data():
    """生成测试数据"""
    app = create_app()
    
    with app.app_context():
        # 清除现有数据（可选）
        print("正在清理现有数据...")
        OperationLog.query.delete()
        Evaluation.query.delete()
        RepairOrder.query.delete()
        Equipment.query.delete()
        User.query.delete()
        db.session.commit()
        
        # ==================== 创建用户 ====================
        print("正在创建用户...")
        
        # 管理员
        admin = User(
            username='admin',
            real_name='系统管理员',
            role=Role.ADMIN,
            phone='13800000000',
            email='admin@school.edu.cn',
            department='信息中心'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        
        # 其他管理员
        admin2 = User(
            username='admin2',
            real_name='李主任',
            role=Role.ADMIN,
            phone='13800000001',
            email='li@school.edu.cn',
            department='教务处'
        )
        admin2.set_password('admin123')
        db.session.add(admin2)
        
        # 维修人员
        repairmen_data = [
            ('repairman1', '张师傅', '13900000001', '维修一组'),
            ('repairman2', '王师傅', '13900000002', '维修二组'),
            ('repairman3', '刘师傅', '13900000003', '维修一组'),
            ('repairman4', '陈师傅', '13900000004', '网络组'),
            ('repairman5', '赵师傅', '13900000005', '维修二组'),
        ]
        
        for username, real_name, phone, dept in repairmen_data:
            user = User(
                username=username,
                real_name=real_name,
                role=Role.REPAIRMAN,
                phone=phone,
                department=dept
            )
            user.set_password('repair123')
            db.session.add(user)
        
        # 教师用户
        teachers_data = [
            ('teacher1', '张老师', '13700000001', '语文组', '高一语文'),
            ('teacher2', '王老师', '13700000002', '数学组', '高二数学'),
            ('teacher3', '李老师', '13700000003', '英语组', '高三英语'),
            ('teacher4', '赵老师', '13700000004', '物理组', '高一物理'),
            ('teacher5', '刘老师', '13700000005', '化学组', '高二化学'),
            ('teacher6', '陈老师', '13700000006', '生物组', '高三生物'),
            ('teacher7', '杨老师', '13700000007', '历史组', '高一历史'),
            ('teacher8', '黄老师', '13700000008', '地理组', '高二地理'),
            ('teacher9', '周老师', '13700000009', '政治组', '高三政治'),
            ('teacher10', '吴老师', '13700000010', '体育组', '体育教研'),
            ('teacher11', '徐老师', '13700000011', '音乐组', '音乐教室'),
            ('teacher12', '孙老师', '13700000012', '美术组', '美术教室'),
            ('teacher13', '朱老师', '13700000013', '信息技术', '机房管理'),
            ('teacher14', '马老师', '13700000014', '实验室', '实验中心'),
            ('teacher15', '胡老师', '13700000015', '图书馆', '图书管理'),
        ]
        
        for username, real_name, phone, dept, office in teachers_data:
            user = User(
                username=username,
                real_name=real_name,
                role=Role.TEACHER,
                phone=phone,
                department=dept,
                email=f'{username}@school.edu.cn'
            )
            user.set_password('teacher123')
            db.session.add(user)
        
        db.session.commit()
        print(f"已创建 {User.query.count()} 个用户")
        
        # ==================== 创建设备台账 ====================
        print("正在创建设备台账...")
        
        equipment_types = ['投影仪', '电脑', '音响', '空调', '电视', '网络设备', '实验设备', '其他']
        locations = [
            '教学楼 A101', '教学楼 A102', '教学楼 A103', '教学楼 A104', '教学楼 A105',
            '教学楼 B201', '教学楼 B202', '教学楼 B203', '教学楼 B204', '教学楼 B205',
            '实验楼 301', '实验楼 302', '实验楼 303', '实验楼 304',
            '办公楼 401', '办公楼 402', '办公楼 403', '办公楼 404',
            '图书馆 101', '图书馆 201', '图书馆 301',
            '机房 1', '机房 2', '机房 3', '机房 4', '机房 5',
            '会议室 1', '会议室 2', '会议室 3',
            '报告厅', '体育馆', '音乐教室', '美术教室'
        ]
        
        equipment_names = [
            ' Epson 投影仪 EB-X06', 'Dell  OptiPlex 7090', 'HP 台式电脑', 'Lenovo ThinkCentre',
            'JBL 音响系统', 'Yamaha 功放', '格力空调 KFR-35GW', '美的空调 KFR-72LW',
            '海信电视 65 英寸', 'TCL 电视 55 英寸', '华为路由器 AR2200', 'H3C 交换机 S5130',
            '显微镜 Olympus CX23', '天平 Mettler Toledo', '示波器 Tektronix TBS1102',
            '无线麦克风 Shure BLX', '打印机 HP LaserJet Pro', '扫描仪 Canon CanoScan',
            'UPS 电源 APC 1000VA', '门禁控制器 Hikvision'
        ]
        
        for i in range(50):
            equip = Equipment(
                equipment_name=random.choice(equipment_names),
                equipment_type=random.choice(equipment_types),
                location=random.choice(locations),
                model=f'Model-{random.randint(1000, 9999)}',
                serial_number=f'SN{datetime.now().year}{str(i+1).zfill(5)}',
                purchase_date=datetime.now() - timedelta(days=random.randint(30, 730)),
                warranty_period=random.choice([12, 24, 36, 48]),
                status=random.choice(['normal', 'normal', 'normal', 'broken', 'repairing']),
                remarks=f'设备备注信息 {i+1}'
            )
            db.session.add(equip)
        
        db.session.commit()
        print(f"已创建 {Equipment.query.count()} 个设备")
        
        # ==================== 创建报修单 ====================
        print("正在创建报修单...")
        
        fault_types = ['无法开机', '显示异常', '声音故障', '网络问题', '硬件损坏', '软件故障', '其他']
        priorities = ['low', 'normal', 'high', 'urgent']
        descriptions = [
            '设备无法正常启动，按下电源键无任何反应',
            '屏幕显示花屏，颜色异常，有横条纹',
            '音响无声，或者声音很小，有杂音',
            '网络连接不稳定，经常掉线',
            '设备外壳破损，按键失灵',
            '系统运行缓慢，经常死机',
            '投影仪灯泡不亮，需要更换',
            '空调不制冷/不制热',
            '电脑蓝屏，无法进入系统',
            '网络端口无信号',
            '打印机卡纸，无法打印',
            '触摸屏无响应',
            '设备发出异常噪音',
            '电源指示灯不亮',
            '遥控器失灵'
        ]
        
        repair_results = [
            '已更换损坏部件，设备恢复正常使用',
            '重新安装系统，问题解决',
            '清洁维护后设备正常工作',
            '调整设置后故障排除',
            '更换灯泡/耗材后正常使用',
            '线路重新连接，信号恢复',
            '软件升级后问题解决',
            '无法修复，建议更换新设备'
        ]
        
        all_users = User.query.all()
        teachers = [u for u in all_users if u.role == Role.TEACHER]
        repairmen = [u for u in all_users if u.role == Role.REPAIRMAN]
        equipments = Equipment.query.all()
        
        # 创建 100 个报修单
        for i in range(100):
            reporter = random.choice(teachers)
            equipment = random.choice(equipments) if random.random() > 0.3 else None
            
            # 随机生成报修时间（过去 30 天内）
            days_ago = random.randint(0, 30)
            hours_ago = random.randint(0, 23)
            report_time = datetime.now() - timedelta(days=days_ago, hours=hours_ago)
            
            order = RepairOrder(
                order_no=f"RP{report_time.strftime('%Y%m%d%H%M%S')}{str(i).zfill(4)}",
                equipment_id=equipment.id if equipment else None,
                equipment_name=equipment.equipment_name if equipment else f'自定义设备{random.randint(1, 20)}',
                location=equipment.location if equipment else random.choice(locations),
                fault_description=random.choice(descriptions),
                fault_type=random.choice(fault_types),
                contact_person=reporter.real_name,
                contact_phone=reporter.phone,
                reporter_id=reporter.id,
                repairman_id=random.choice(repairmen).id if random.random() > 0.2 else None,
                status=random.choice([Status.PENDING, Status.PROCESSING, Status.COMPLETED, Status.COMPLETED, Status.COMPLETED, Status.UNFIXABLE]),
                priority=random.choice(priorities),
                report_time=report_time,
                created_at=report_time
            )
            
            # 如果已分配维修人员，设置接单时间
            if order.repairman_id and order.status in [Status.PROCESSING, Status.COMPLETED, Status.UNFIXABLE]:
                order.accept_time = report_time + timedelta(hours=random.randint(1, 8))
            
            # 如果是已完成状态，设置完成时间和维修结果
            if order.status in [Status.COMPLETED, Status.UNFIXABLE]:
                order.start_time = order.accept_time + timedelta(hours=random.randint(1, 12)) if order.accept_time else None
                order.complete_time = order.start_time + timedelta(hours=random.randint(1, 24)) if order.start_time else None
                order.repair_result = random.choice(repair_results)
                order.repair_notes = f'维修备注：{random.choice(["常规维护", "更换配件", "系统重装", "清洁保养"])}'
                order.parts_used = random.choice(['无', '灯泡 x1', '电源线 x1', '遥控器电池 x2', '滤网 x1'])
                order.cost = random.choice([0, 0, 0, 50, 100, 200, 500]) if order.status == Status.COMPLETED else 0
            
            db.session.add(order)
        
        db.session.commit()
        
        # 为已完成的报修单添加评价
        completed_orders = RepairOrder.query.filter_by(status=Status.COMPLETED).all()
        for order in completed_orders[:30]:  # 给前 30 个已完成的订单添加评价
            if not order.is_evaluated:
                evaluation = Evaluation(
                    order_id=order.id,
                    user_id=order.reporter_id,
                    rating=random.choice([3, 4, 5, 5, 5]),  # 大部分是好评
                    comment=random.choice([
                        '维修及时，服务态度好',
                        '技术专业，问题很快解决',
                        '满意，谢谢师傅',
                        '维修速度快，效果好',
                        '师傅很专业，讲解详细',
                        '',
                        '不错'
                    ])
                )
                order.is_evaluated = True
                db.session.add(evaluation)
        
        db.session.commit()
        
        # 创建一些操作日志
        print("正在创建操作日志...")
        users = User.query.all()
        orders = RepairOrder.query.all()
        
        actions = ['登录', '提交报修单', '查看报修单', '分配报修单', '更新状态', '评价', '导出记录']
        for _ in range(50):
            log = OperationLog(
                user_id=random.choice(users).id,
                action=random.choice(actions),
                target_type=random.choice(['order', 'equipment', 'user']),
                target_id=random.choice(orders).id if orders else None,
                details='系统自动生成的测试日志',
                ip_address=f'192.168.1.{random.randint(1, 254)}'
            )
            db.session.add(log)
        
        db.session.commit()
        
        # ==================== 输出测试结果 ====================
        print("\n" + "="*50)
        print("测试数据生成完成！")
        print("="*50)
        print(f"用户总数：{User.query.count()}")
        print(f"  - 管理员：{User.query.filter_by(role=Role.ADMIN).count()}")
        print(f"  - 维修人员：{User.query.filter_by(role=Role.REPAIRMAN).count()}")
        print(f"  - 教师：{User.query.filter_by(role=Role.TEACHER).count()}")
        print(f"设备总数：{Equipment.query.count()}")
        print(f"报修单总数：{RepairOrder.query.count()}")
        print(f"  - 待处理：{RepairOrder.query.filter_by(status=Status.PENDING).count()}")
        print(f"  - 维修中：{RepairOrder.query.filter_by(status=Status.PROCESSING).count()}")
        print(f"  - 已完成：{RepairOrder.query.filter_by(status=Status.COMPLETED).count()}")
        print(f"  - 无法修复：{RepairOrder.query.filter_by(status=Status.UNFIXABLE).count()}")
        print(f"评价总数：{Evaluation.query.count()}")
        print(f"操作日志数：{OperationLog.query.count()}")
        print("="*50)
        print("\n测试账号信息：")
        print("-"*50)
        print("管理员:")
        print("  用户名：admin     密码：admin123")
        print("  用户名：admin2    密码：admin123")
        print("\n维修人员:")
        print("  用户名：repairman1-5  密码：repair123")
        print("\n教师:")
        print("  用户名：teacher1-15   密码：teacher123")
        print("="*50)


if __name__ == '__main__':
    generate_test_data()
