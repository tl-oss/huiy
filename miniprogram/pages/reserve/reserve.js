const app = getApp()
const api = require('../../utils/api.js')

Page({
  data: {
    roomId: 0,
    room: null,
    date: '',
    startTime: '',
    endTime: '',
    title: '',
    user: null,
    isLoggedIn: false,
    submitting: false
  },

  onLoad(options) {
    const roomId = options.id
    const date = options.date || this.formatDate(new Date())
    const userInfo = app.globalData.userInfo

    this.setData({
      roomId,
      date,
      user: userInfo,
      isLoggedIn: !!userInfo
    })

    api.getRoomDetail(roomId).then(data => {
      this.setData({ room: data })
    })
  },

  onShow() {
    const userInfo = app.globalData.userInfo
    if (userInfo) {
      this.setData({ user: userInfo, isLoggedIn: true })
    }
  },

  formatDate(date) {
    const y = date.getFullYear()
    const m = (date.getMonth() + 1).toString().padStart(2, '0')
    const d = date.getDate().toString().padStart(2, '0')
    return y + '-' + m + '-' + d
  },

  onLogin() {
    wx.showLoading({ title: '登录中...' })
    app.ensureLogin().then((data) => {
      wx.hideLoading()
      this.setData({ user: data.user, isLoggedIn: true })
    }).catch(() => {
      wx.hideLoading()
      wx.showToast({ title: '登录失败', icon: 'none' })
    })
  },

  onDateChange(e) {
    this.setData({ date: e.detail.value })
  },

  onStartTimeChange(e) {
    this.setData({ startTime: e.detail.value })
  },

  onEndTimeChange(e) {
    this.setData({ endTime: e.detail.value })
  },

  onTitleInput(e) {
    this.setData({ title: e.detail.value })
  },

  onSubmit() {
    const { roomId, room, date, startTime, endTime, title, user } = this.data

    if (!this.data.isLoggedIn || !user) {
      wx.showToast({ title: '请先登录', icon: 'none' })
      return
    }
    if (!date) {
      wx.showToast({ title: '请选择日期', icon: 'none' })
      return
    }
    if (!startTime) {
      wx.showToast({ title: '请选择开始时间', icon: 'none' })
      return
    }
    if (!endTime) {
      wx.showToast({ title: '请选择结束时间', icon: 'none' })
      return
    }
    if (!title.trim()) {
      wx.showToast({ title: '请输入会议主题', icon: 'none' })
      return
    }

    const userName = user.real_name || user.nick_name || ''
    const userPhone = user.phone || ''
    const userEmail = user.email || ''

    if (!userName) {
      wx.showToast({ title: '请先在个人中心填写姓名', icon: 'none' })
      return
    }

    this.setData({ submitting: true })

    api.createReservation({
      room: roomId,
      user: user.id,
      date: date,
      start_time: startTime,
      end_time: endTime,
      title: title.trim(),
      user_name: userName,
      user_phone: userPhone,
      user_email: userEmail
    }).then((res) => {
      const needApproval = room && room.need_approval
      const msg = needApproval ? '预约已提交，等待审批' : '预约成功'
      wx.showToast({ title: msg, icon: 'success' })
      setTimeout(() => {
        wx.switchTab({ url: '/pages/myreservations/myreservations' })
      }, 1500)
    }).catch(err => {
      const msg = (err && err.non_field_errors) ? err.non_field_errors[0]
        : (err && err.detail) ? err.detail
        : (err && err.error) ? err.error
        : '预约失败，请检查信息'
      wx.showToast({ title: msg, icon: 'none', duration: 2500 })
    }).finally(() => {
      this.setData({ submitting: false })
    })
  }
})
