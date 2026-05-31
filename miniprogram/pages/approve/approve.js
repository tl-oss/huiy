const app = getApp()
const api = require('../../utils/api.js')

Page({
  data: {
    user: null,
    isAdmin: false,
    reservations: [],
    loading: true,
    processingId: null
  },

  onLoad() {
    this.checkAdmin()
  },

  onShow() {
    if (this.data.isAdmin) {
      this.loadPendingReservations()
    }
  },

  onPullDownRefresh() {
    if (this.data.isAdmin) {
      this.loadPendingReservations()
    } else {
      wx.stopPullDownRefresh()
    }
  },

  checkAdmin() {
    const userInfo = app.globalData.userInfo
    if (userInfo && userInfo.is_admin) {
      this.setData({ user: userInfo, isAdmin: true })
      this.loadPendingReservations()
    } else {
      this.setData({ loading: false })
    }
  },

  onLogin() {
    wx.showLoading({ title: '登录中...' })
    app.ensureLogin().then((data) => {
      wx.hideLoading()
      if (data.user && data.user.is_admin) {
        this.setData({ user: data.user, isAdmin: true })
        this.loadPendingReservations()
      } else {
        wx.showToast({ title: '您没有管理权限', icon: 'none' })
        this.setData({ user: data.user, isAdmin: false })
      }
    }).catch(() => {
      wx.hideLoading()
      wx.showToast({ title: '登录失败', icon: 'none' })
    })
  },

  loadPendingReservations() {
    const openid = app.globalData.openid
    this.setData({ loading: true })
    api.getPendingReservations(openid).then(data => {
      this.setData({ reservations: data, loading: false })
      wx.stopPullDownRefresh()
    }).catch(err => {
      this.setData({ loading: false })
      wx.stopPullDownRefresh()
      if (err && err.error === '无权限') {
        wx.showToast({ title: '您没有管理权限', icon: 'none' })
        this.setData({ isAdmin: false })
      } else {
        wx.showToast({ title: '加载失败', icon: 'none' })
      }
    })
  },

  onApprove(e) {
    const id = e.currentTarget.dataset.id
    wx.showModal({
      title: '确认通过',
      content: '确定要通过这个预约吗？',
      success: (res) => {
        if (res.confirm) {
          this.doApprove(id, 'approve', '')
        }
      }
    })
  },

  onReject(e) {
    const id = e.currentTarget.dataset.id
    wx.showModal({
      title: '拒绝预约',
      editable: true,
      placeholderText: '请输入拒绝原因（选填）',
      success: (res) => {
        if (res.confirm) {
          this.doApprove(id, 'reject', res.content || '')
        }
      }
    })
  },

  doApprove(id, action, reason) {
    this.setData({ processingId: id })
    api.approveReservation(id, action, reason).then(() => {
      this.setData({ processingId: null })
      wx.showToast({ title: action === 'approve' ? '审批通过' : '已拒绝', icon: 'success' })
      this.loadPendingReservations()
    }).catch(() => {
      this.setData({ processingId: null })
      wx.showToast({ title: '操作失败', icon: 'none' })
    })
  }
})
