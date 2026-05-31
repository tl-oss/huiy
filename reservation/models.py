from django.db import models


class WeChatUser(models.Model):
    openid = models.CharField('微信OpenID', max_length=100, unique=True)
    nick_name = models.CharField('昵称', max_length=100, blank=True, default='')
    avatar_url = models.URLField('头像URL', blank=True, default='')
    real_name = models.CharField('真实姓名', max_length=50, blank=True, default='')
    phone = models.CharField('联系电话', max_length=20, blank=True, default='')
    email = models.EmailField('邮箱', blank=True, default='')
    is_admin = models.BooleanField('是否管理员', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '微信用户'
        verbose_name_plural = '微信用户'
        ordering = ['-created_at']

    def __str__(self):
        return self.real_name or self.nick_name or self.openid


class Equipment(models.Model):
    name = models.CharField('设备名称', max_length=50)
    icon = models.CharField('图标标识', max_length=50, blank=True, default='')

    class Meta:
        verbose_name = '设备标签'
        verbose_name_plural = '设备标签'
        ordering = ['id']

    def __str__(self):
        return self.name


class RoomImage(models.Model):
    room = models.ForeignKey('Room', on_delete=models.CASCADE, related_name='images', verbose_name='会议室')
    image_url = models.URLField('图片URL')
    sort_order = models.PositiveIntegerField('排序', default=0)

    class Meta:
        verbose_name = '会议室图片'
        verbose_name_plural = '会议室图片'
        ordering = ['sort_order', 'id']

    def __str__(self):
        return f'{self.room.name} - 图片{self.id}'


class Room(models.Model):
    name = models.CharField('会议室名称', max_length=100)
    location = models.CharField('位置', max_length=200)
    capacity = models.PositiveIntegerField('容纳人数')
    description = models.TextField('描述', blank=True, default='')
    available_time_start = models.TimeField('可预约开始时间', default='08:00')
    available_time_end = models.TimeField('可预约结束时间', default='20:00')
    equipment = models.ManyToManyField(Equipment, verbose_name='设备标签', blank=True)
    need_approval = models.BooleanField('需要审批', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        verbose_name = '会议室'
        verbose_name_plural = '会议室'
        ordering = ['id']

    def __str__(self):
        return self.name


class Reservation(models.Model):
    STATUS_CHOICES = [
        ('pending', '待审批'),
        ('approved', '预约成功'),
        ('rejected', '已拒绝'),
        ('cancelled', '已取消'),
    ]

    room = models.ForeignKey(Room, on_delete=models.CASCADE, verbose_name='会议室', related_name='reservations')
    user = models.ForeignKey(WeChatUser, on_delete=models.CASCADE, verbose_name='预约用户', related_name='reservations', null=True, blank=True)
    user_name = models.CharField('预约人', max_length=100)
    user_phone = models.CharField('联系电话', max_length=20, blank=True, default='')
    user_email = models.EmailField('邮箱', blank=True, default='')
    date = models.DateField('预约日期')
    start_time = models.TimeField('开始时间')
    end_time = models.TimeField('结束时间')
    title = models.CharField('会议主题', max_length=200)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='approved')
    reject_reason = models.TextField('拒绝原因', blank=True, default='')
    notified = models.BooleanField('已发送通知', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    approved_at = models.DateTimeField('审批时间', null=True, blank=True)

    class Meta:
        verbose_name = '预约记录'
        verbose_name_plural = '预约记录'
        ordering = ['-date', '-start_time']

    def __str__(self):
        return f'{self.room.name} - {self.date} {self.start_time}-{self.end_time}'
