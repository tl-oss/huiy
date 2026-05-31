import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from datetime import date, timedelta
from django.contrib.auth.models import User
from reservation.models import Room, Reservation, Equipment, RoomImage, WeChatUser

today = date.today()
tomorrow = today + timedelta(days=1)
day_after = today + timedelta(days=2)

equipment_data = [
    {'name': '投影仪', 'icon': 'projector'},
    {'name': '白板', 'icon': 'whiteboard'},
    {'name': '视频会议系统', 'icon': 'video-conference'},
    {'name': '电视屏幕', 'icon': 'tv'},
    {'name': '音响系统', 'icon': 'audio'},
    {'name': 'WiFi', 'icon': 'wifi'},
]

equipment_map = {}
for eq_data in equipment_data:
    eq, _ = Equipment.objects.get_or_create(name=eq_data['name'], defaults=eq_data)
    equipment_map[eq_data['name']] = eq

rooms_data = [
    {
        'name': '朝阳厅',
        'location': 'A栋3楼301',
        'capacity': 20,
        'description': '大型会议室，配备投影仪、白板、视频会议系统',
        'available_time_start': '08:00',
        'available_time_end': '20:00',
        'need_approval': False,
        'equipment': ['投影仪', '白板', '视频会议系统', 'WiFi'],
        'images': [
            'https://images.unsplash.com/photo-1497366216548-37526070297c?w=800',
            'https://images.unsplash.com/photo-1462826303086-329426d1aef5?w=800',
        ]
    },
    {
        'name': '明月厅',
        'location': 'A栋3楼302',
        'capacity': 12,
        'description': '中型会议室，配备投影仪、白板',
        'available_time_start': '08:00',
        'available_time_end': '20:00',
        'need_approval': False,
        'equipment': ['投影仪', '白板', 'WiFi'],
        'images': [
            'https://images.unsplash.com/photo-1497366811353-6870744d04b2?w=800',
        ]
    },
    {
        'name': '星光厅',
        'location': 'B栋2楼205',
        'capacity': 8,
        'description': '小型会议室，适合小组讨论',
        'available_time_start': '09:00',
        'available_time_end': '18:00',
        'need_approval': False,
        'equipment': ['电视屏幕', 'WiFi'],
        'images': [
            'https://images.unsplash.com/photo-1497215842964-222b430dc094?w=800',
        ]
    },
    {
        'name': '云海厅',
        'location': 'B栋5楼501',
        'capacity': 50,
        'description': '大型多功能厅，适合公司培训和大型会议，需管理员审批',
        'available_time_start': '08:00',
        'available_time_end': '21:00',
        'need_approval': True,
        'equipment': ['投影仪', '白板', '视频会议系统', '音响系统', 'WiFi'],
        'images': [
            'https://images.unsplash.com/photo-1505373877841-8d25f7d46678?w=800',
            'https://images.unsplash.com/photo-1511578314322-379afb476865?w=800',
        ]
    },
    {
        'name': '竹韵厅',
        'location': 'C栋1楼106',
        'capacity': 6,
        'description': '小型讨论室，配备电视屏幕，需管理员审批',
        'available_time_start': '09:00',
        'available_time_end': '18:00',
        'need_approval': True,
        'equipment': ['电视屏幕', 'WiFi'],
        'images': [
            'https://images.unsplash.com/photo-1552664730-d307ca884978?w=800',
        ]
    },
]

for room_data in rooms_data:
    equipment_names = room_data.pop('equipment', [])
    image_urls = room_data.pop('images', [])

    room, created = Room.objects.get_or_create(
        name=room_data['name'],
        defaults=room_data
    )

    if equipment_names:
        room.equipment.set([equipment_map[name] for name in equipment_names if name in equipment_map])

    if created:
        for idx, img_url in enumerate(image_urls):
            RoomImage.objects.create(room=room, image_url=img_url, sort_order=idx)

users_data = [
    {
        'openid': 'mock_admin_user_001',
        'nick_name': '管理员',
        'real_name': '系统管理员',
        'phone': '13800000000',
        'email': 'admin@example.com',
        'is_admin': True,
    },
    {
        'openid': 'mock_user_zhangsan',
        'nick_name': '张三',
        'real_name': '张三',
        'phone': '13800001111',
        'email': 'zhangsan@example.com',
        'is_admin': False,
    },
    {
        'openid': 'mock_user_lisi',
        'nick_name': '李四',
        'real_name': '李四',
        'phone': '13800002222',
        'email': 'lisi@example.com',
        'is_admin': False,
    },
]

user_map = {}
for user_data in users_data:
    user, _ = WeChatUser.objects.get_or_create(
        openid=user_data['openid'],
        defaults=user_data
    )
    user_map[user_data['openid']] = user

admin_user = WeChatUser.objects.get(openid='mock_admin_user_001')
zhangsan = WeChatUser.objects.get(openid='mock_user_zhangsan')
lisi = WeChatUser.objects.get(openid='mock_user_lisi')

reservations_data = [
    {
        'room_name': '朝阳厅',
        'user': zhangsan,
        'user_name': '张三',
        'user_phone': '13800001111',
        'user_email': 'zhangsan@example.com',
        'date': today,
        'start_time': '09:00',
        'end_time': '10:30',
        'title': '产品需求评审会',
        'status': 'approved',
    },
    {
        'room_name': '明月厅',
        'user': lisi,
        'user_name': '李四',
        'user_phone': '13800002222',
        'user_email': 'lisi@example.com',
        'date': today,
        'start_time': '14:00',
        'end_time': '15:30',
        'title': '技术方案讨论',
        'status': 'approved',
    },
    {
        'room_name': '星光厅',
        'user': zhangsan,
        'user_name': '张三',
        'user_phone': '13800001111',
        'user_email': 'zhangsan@example.com',
        'date': tomorrow,
        'start_time': '10:00',
        'end_time': '11:30',
        'title': '周报汇报',
        'status': 'approved',
    },
    {
        'room_name': '朝阳厅',
        'user': lisi,
        'user_name': '李四',
        'user_phone': '13800002222',
        'user_email': 'lisi@example.com',
        'date': tomorrow,
        'start_time': '14:00',
        'end_time': '16:00',
        'title': '客户方案沟通会',
        'status': 'approved',
    },
    {
        'room_name': '云海厅',
        'user': zhangsan,
        'user_name': '张三',
        'user_phone': '13800001111',
        'user_email': 'zhangsan@example.com',
        'date': day_after,
        'start_time': '09:00',
        'end_time': '12:00',
        'title': '全员季度培训',
        'status': 'pending',
    },
    {
        'room_name': '竹韵厅',
        'user': lisi,
        'user_name': '李四',
        'user_phone': '13800002222',
        'user_email': 'lisi@example.com',
        'date': day_after,
        'start_time': '14:00',
        'end_time': '15:00',
        'title': '一对一沟通',
        'status': 'pending',
    },
]

for res_data in reservations_data:
    room = Room.objects.get(name=res_data.pop('room_name'))
    Reservation.objects.get_or_create(
        room=room,
        date=res_data['date'],
        start_time=res_data['start_time'],
        end_time=res_data['end_time'],
        defaults=res_data,
    )

if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')

print('演示数据插入完成！')
print(f'设备标签数量: {Equipment.objects.count()}')
print(f'微信用户数量: {WeChatUser.objects.count()}')
print(f'会议室数量: {Room.objects.count()}')
print(f'预约记录数量: {Reservation.objects.count()}')
print(f'待审批预约数量: {Reservation.objects.filter(status="pending").count()}')
print('')
print('Django 管理员账号: admin / admin123')
print('')
print('演示微信用户:')
print('  - 管理员: mock_admin_user_001 / 系统管理员')
print('  - 普通用户: mock_user_zhangsan / 张三')
print('  - 普通用户: mock_user_lisi / 李四')
print('')
print('需要审批的会议室: ' + ', '.join([r.name for r in Room.objects.filter(need_approval=True)]))
