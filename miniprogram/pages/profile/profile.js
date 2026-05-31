const app = getApp()
const api = require('../../utils/api.js')

Page({
  data: {
    userInfo: null,
    isLoggedIn: false,
    editing: false,
    realName: '',
    phone: '',
    email: ''
  },

  onLoad() {
    this.loadUserInfo()
  },

  onShow() {
    this.loadUserInfo()
  },

  loadUserInfo() {
    const userInfo = app.globalData.userInfo
    if (userInfo) {
      this.setData({
        userInfo,
        isLoggedIn: true,
        realName: userInfo.real_name || '',
        phone: userInfo.phone || '',
        email: userInfo.email || ''
      })
    }
  },

  onLogin() {
    wx.showLoading({ title: '登录中...' })
    app.ensureLogin().then(() => {
      wx.hideLoading()
      this.loadUserInfo()
      wx.showToast({ title: '登录成功', icon: 'success' })
    }).catch(() => {
      wx.hideLoading()
      wx.showToast({ title: '登录失败', icon: 'none' })
    })
  },

  onEdit() {
    this.setData({ editing: true })
  },

  onCancelEdit() {
    this.setData({
      editing: false,
      realName: this.data.userInfo.real_name || '',
      phone: this.data.userInfo.phone || '',
      email: this.data.userInfo.email || ''
    })
  },

  onRealNameInput(e) {
    this.setData({ realName: e.detail.value })
  },

  onPhoneInput(e) {
    this.setData({ phone: e.detail.value })
  },

  onEmailInput(e) {
    this.setData({ email: e.detail.value })
  },

  onSave() {
    const openid = app.globalData.openid
    if (!openid) return

    wx.showLoading({ title: '保存中...' })
    api.updateUserInfo({
      openid,
      real_name: this.data.realName,
      phone: this.data.phone,
      email: this.data.email
    }).then((data) => {
      app.updateUserInfo(data)
      this.loadUserInfo()
      this.setData({ editing: false })
      wx.hideLoading()
      wx.showToast({ title: '保存成功', icon: 'success' })
    }).catch(() => {
      wx.hideLoading()
      wx.showToast({ title: '保存失败', icon: 'none' })
    })
  },

  goToApprove() {
    wx.navigateTo({ url: '/pages/approve/approve' })
  }
})
