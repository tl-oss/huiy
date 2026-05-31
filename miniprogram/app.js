const api = require('./utils/api.js')

App({
  onLaunch() {
    const openid = wx.getStorageSync('openid')
    const userInfo = wx.getStorageSync('userInfo')
    if (openid) {
      this.globalData.openid = openid
    }
    if (userInfo) {
      this.globalData.userInfo = userInfo
    }
  },

  wxLogin() {
    return new Promise((resolve, reject) => {
      wx.login({
        success: (res) => {
          if (res.code) {
            api.wxLogin(res.code, '', '').then((data) => {
              this.globalData.openid = data.openid
              this.globalData.userInfo = data.user
              wx.setStorageSync('openid', data.openid)
              wx.setStorageSync('userInfo', data.user)
              resolve(data)
            }).catch(reject)
          } else {
            reject(new Error('登录失败'))
          }
        },
        fail: reject
      })
    })
  },

  ensureLogin() {
    if (this.globalData.openid) {
      return Promise.resolve({
        openid: this.globalData.openid,
        user: this.globalData.userInfo
      })
    }
    return this.wxLogin()
  },

  updateUserInfo(userInfo) {
    this.globalData.userInfo = userInfo
    wx.setStorageSync('userInfo', userInfo)
  },

  globalData: {
    openid: '',
    userInfo: null
  }
})
