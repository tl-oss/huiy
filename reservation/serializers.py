from rest_framework import serializers
from .models import Room, Reservation, WeChatUser, Equipment, RoomImage


class EquipmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Equipment
        fields = ['id', 'name', 'icon']


class RoomImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoomImage
        fields = ['id', 'image_url', 'sort_order']


class RoomSerializer(serializers.ModelSerializer):
    equipment = EquipmentSerializer(many=True, read_only=True)
    images = RoomImageSerializer(many=True, read_only=True)

    class Meta:
        model = Room
        fields = ['id', 'name', 'location', 'capacity', 'description',
                  'available_time_start', 'available_time_end', 'need_approval',
                  'equipment', 'images', 'created_at']


class WeChatUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = WeChatUser
        fields = ['id', 'openid', 'nick_name', 'avatar_url', 'real_name', 'phone', 'email', 'is_admin']
        read_only_fields = ['openid']


class ReservationSerializer(serializers.ModelSerializer):
    room_name = serializers.CharField(source='room.name', read_only=True)
    room_location = serializers.CharField(source='room.location', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    user_info = WeChatUserSerializer(source='user', read_only=True)

    class Meta:
        model = Reservation
        fields = ['id', 'room', 'room_name', 'room_location', 'user', 'user_info',
                  'user_name', 'user_phone', 'user_email', 'date', 'start_time',
                  'end_time', 'title', 'status', 'status_display', 'reject_reason',
                  'created_at', 'approved_at']
        read_only_fields = ['status', 'created_at', 'approved_at']


class ReservationCreateSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Reservation
        fields = ['room', 'user', 'user_name', 'user_phone', 'user_email',
                  'date', 'start_time', 'end_time', 'title', 'status', 'status_display']
        read_only_fields = ['status', 'status_display']

    def validate(self, data):
        room = data['room']
        date = data['date']
        start_time = data['start_time']
        end_time = data['end_time']

        if start_time >= end_time:
            raise serializers.ValidationError('结束时间必须晚于开始时间')

        if start_time < room.available_time_start:
            raise serializers.ValidationError(
                f'开始时间不能早于可预约时间 {room.available_time_start}'
            )

        if end_time > room.available_time_end:
            raise serializers.ValidationError(
                f'结束时间不能晚于可预约时间 {room.available_time_end}'
            )

        overlapping = Reservation.objects.filter(
            room=room,
            date=date,
            status__in=['approved', 'pending'],
            start_time__lt=end_time,
            end_time__gt=start_time,
        )

        if self.instance:
            overlapping = overlapping.exclude(pk=self.instance.pk)

        if overlapping.exists():
            raise serializers.ValidationError('该会议室在此时间段已被预约或待审批')

        return data

    def create(self, validated_data):
        room = validated_data['room']
        if room.need_approval:
            validated_data['status'] = 'pending'
        else:
            validated_data['status'] = 'approved'
        return super().create(validated_data)


class ReservationApproveSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=['approve', 'reject'])
    reason = serializers.CharField(required=False, default='')
