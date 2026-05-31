const api = require('../../utils/api.js')

Page({
  data: {
    rooms: [],
    loading: true
  },

  onLoad() {
    this.loadRooms()
  },

  onPullDownRefresh() {
    this.loadRooms()
  },

  loadRooms() {
    api.getRooms().then(data => {
      this.setData({ rooms: data, loading: false })
      wx.stopPullDownRefresh()
    }).catch(err => {
      this.setData({ loading: false })
      wx.stopPullDownRefresh()
      wx.showToast({ title: '加载失败', icon: 'none' })
    })
  },

  goToDetail(e) {
    const id = e.currentTarget.dataset.id
    wx.navigateTo({ url: '/pages/detail/detail?id=' + id })
  }
})
