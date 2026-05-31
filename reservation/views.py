from datetime import datetime
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.conf import settings
from django.core.mail import send_mail
from .models import Room, Reservation, WeChatUser, Equipment
from .serializers import (
    RoomSerializer,
    ReservationSerializer,
    ReservationCreateSerializer,
    ReservationApproveSerializer,
    WeChatUserSerializer,
    EquipmentSerializer,
)


def send_notification_email(reservation, action):
    try:
        if not reservation.user_email and not (reservation.user and reservation.user.email):
            return
        email = reservation.user_email or reservation.user.email
        if not email:
            return

        subject_map = {
            'created': '预约申请已提交',
            'approved': '预约已通过审批',
            'rejected': '预约已被拒绝',
            'cancelled': '预约已取消',
        }
        subject = f'[会议室预约] {subject_map.get(action, "预约状态更新")}'
        message = f"""
会议室预约通知：

会议主题：{reservation.title}
会议室：{reservation.room.name} ({reservation.room.location})
日期：{reservation.date}
时间：{reservation.start_time} - {reservation.end_time}
预约人：{reservation.user_name}

当前状态：{reservation.get_status_display()}
"""
        if action == 'rejected' and reservation.reject_reason:
            message += f'\n拒绝原因：{reservation.reject_reason}\n'

        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=True,
        )
        reservation.notified = True
        reservation.save(update_fields=['notified'])
    except Exception:
        pass


@api_view(['POST'])
def wx_login(request):
    code = request.data.get('code')
    if not code:
        return Response({'error': '缺少code参数'}, status=status.HTTP_400_BAD_REQUEST)

    import hashlib
    mock_openid = 'mock_' + hashlib.md5(code.encode()).hexdigest()[:16]

    user, created = WeChatUser.objects.get_or_create(
        openid=mock_openid,
        defaults={
            'nick_name': request.data.get('nick_name', ''),
            'avatar_url': request.data.get('avatar_url', ''),
        }
    )

    if not created:
        if request.data.get('nick_name'):
            user.nick_name = request.data['nick_name']
        if request.data.get('avatar_url'):
            user.avatar_url = request.data['avatar_url']
        user.save()

    serializer = WeChatUserSerializer(user)
    return Response({
        'openid': mock_openid,
        'user': serializer.data,
        'is_new': created,
    })


@api_view(['POST'])
def user_update(request):
    openid = request.data.get('openid')
    if not openid:
        return Response({'error': '缺少openid参数'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        user = WeChatUser.objects.get(openid=openid)
    except WeChatUser.DoesNotExist:
        return Response({'error': '用户不存在'}, status=status.HTTP_404_NOT_FOUND)

    serializer = WeChatUserSerializer(user, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def user_detail(request):
    openid = request.query_params.get('openid')
    if not openid:
        return Response({'error': '缺少openid参数'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        user = WeChatUser.objects.get(openid=openid)
    except WeChatUser.DoesNotExist:
        return Response({'error': '用户不存在'}, status=status.HTTP_404_NOT_FOUND)

    serializer = WeChatUserSerializer(user)
    return Response(serializer.data)


@api_view(['GET'])
def equipment_list(request):
    equipment = Equipment.objects.all()
    serializer = EquipmentSerializer(equipment, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def room_list(request):
    rooms = Room.objects.all()
    serializer = RoomSerializer(rooms, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def room_detail(request, pk):
    try:
        room = Room.objects.get(pk=pk)
    except Room.DoesNotExist:
        return Response({'error': '会议室不存在'}, status=status.HTTP_404_NOT_FOUND)

    serializer = RoomSerializer(room)
    return Response(serializer.data)


@api_view(['GET'])
def room_reservations(request, pk):
    try:
        room = Room.objects.get(pk=pk)
    except Room.DoesNotExist:
        return Response({'error': '会议室不存在'}, status=status.HTTP_404_NOT_FOUND)

    date = request.query_params.get('date')
    queryset = Reservation.objects.filter(room=room, status__in=['approved', 'pending'])
    if date:
        queryset = queryset.filter(date=date)

    serializer = ReservationSerializer(queryset, many=True)
    return Response(serializer.data)


@api_view(['POST'])
def reservation_create(request):
    serializer = ReservationCreateSerializer(data=request.data)
    if serializer.is_valid():
        reservation = serializer.save()
        send_notification_email(reservation, 'created')
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def reservation_list(request):
    user_id = request.query_params.get('user_id')
    openid = request.query_params.get('openid')
    status_filter = request.query_params.get('status')

    queryset = Reservation.objects.all()

    if openid:
        try:
            user = WeChatUser.objects.get(openid=openid)
            queryset = queryset.filter(user=user)
        except WeChatUser.DoesNotExist:
            pass
    elif user_id:
        queryset = queryset.filter(user_id=user_id)

    if status_filter:
        queryset = queryset.filter(status=status_filter)

    serializer = ReservationSerializer(queryset, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def pending_reservations(request):
    openid = request.query_params.get('openid')
    if openid:
        try:
            user = WeChatUser.objects.get(openid=openid)
            if not user.is_admin:
                return Response({'error': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        except WeChatUser.DoesNotExist:
            return Response({'error': '用户不存在'}, status=status.HTTP_404_NOT_FOUND)

    queryset = Reservation.objects.filter(status='pending')
    serializer = ReservationSerializer(queryset, many=True)
    return Response(serializer.data)


@api_view(['POST'])
def reservation_approve(request, pk):
    try:
        reservation = Reservation.objects.get(pk=pk, status='pending')
    except Reservation.DoesNotExist:
        return Response({'error': '预约记录不存在或已处理'}, status=status.HTTP_404_NOT_FOUND)

    serializer = ReservationApproveSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    action = serializer.validated_data['action']
    reason = serializer.validated_data.get('reason', '')

    if action == 'approve':
        reservation.status = 'approved'
    else:
        reservation.status = 'rejected'
        reservation.reject_reason = reason

    reservation.approved_at = datetime.now()
    reservation.save()

    send_notification_email(reservation, action)
    return Response({'message': '操作成功', 'status': reservation.status})


@api_view(['POST'])
def reservation_cancel(request, pk):
    try:
        reservation = Reservation.objects.get(pk=pk, status__in=['approved', 'pending'])
    except Reservation.DoesNotExist:
        return Response({'error': '预约记录不存在或已取消'}, status=status.HTTP_404_NOT_FOUND)

    reservation.status = 'cancelled'
    reservation.save()
    send_notification_email(reservation, 'cancelled')
    return Response({'message': '预约已取消'})
