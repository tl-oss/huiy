const app = getApp()
const api = require('../../utils/api.js')

Page({
  data: {
    user: null,
    isLoggedIn: false,
    reservations: [],
    loading: true
  },

  onLoad() {
    const userInfo = app.globalData.userInfo
    if (userInfo) {
      this.setData({ user: userInfo, isLoggedIn: true })
      this.loadReservations(userInfo)
    } else {
      this.setData({ loading: false })
    }
  },

  onShow() {
    const userInfo = app.globalData.userInfo
    if (userInfo) {
      this.setData({ user: userInfo, isLoggedIn: true })
      this.loadReservations(userInfo)
    } else {
      this.setData({ loading: false })
    }
  },

  onPullDownRefresh() {
    if (this.data.user) {
      this.loadReservations(this.data.user)
    } else {
      wx.stopPullDownRefresh()
    }
  },

  onLogin() {
    wx.showLoading({ title: '登录中...' })
    app.ensureLogin().then((data) => {
      wx.hideLoading()
      this.setData({ user: data.user, isLoggedIn: true })
      this.loadReservations(data.user)
    }).catch(() => {
      wx.hideLoading()
      wx.showToast({ title: '登录失败', icon: 'none' })
    })
  },

  loadReservations(user) {
    this.setData({ loading: true })
    api.getReservations(user ? user.openid : '').then(data => {
      this.setData({ reservations: data, loading: false })
      wx.stopPullDownRefresh()
    }).catch(() => {
      this.setData({ loading: false })
      wx.stopPullDownRefresh()
      wx.showToast({ title: '加载失败', icon: 'none' })
    })
  },

  onCancelReservation(e) {
    const id = e.currentTarget.dataset.id
    wx.showModal({
      title: '确认取消',
      content: '确定要取消这个预约吗？',
      success: (res) => {
        if (res.confirm) {
          api.cancelReservation(id).then(() => {
            wx.showToast({ title: '已取消', icon: 'success' })
            this.loadReservations(this.data.user)
          }).catch(() => {
            wx.showToast({ title: '取消失败', icon: 'none' })
          })
        }
      }
    })
  }
})
