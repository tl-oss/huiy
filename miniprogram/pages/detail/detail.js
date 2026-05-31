const api = require('../../utils/api.js')

Page({
  data: {
    room: null,
    reservations: [],
    selectedDate: '',
    loading: true
  },

  onLoad(options) {
    const id = options.id
    this.roomId = id
    const today = this.formatDate(new Date())
    this.setData({ selectedDate: today })
    this.loadRoomDetail(id)
    this.loadReservations(id, today)
  },

  formatDate(date) {
    const y = date.getFullYear()
    const m = (date.getMonth() + 1).toString().padStart(2, '0')
    const d = date.getDate().toString().padStart(2, '0')
    return y + '-' + m + '-' + d
  },

  loadRoomDetail(id) {
    api.getRoomDetail(id).then(data => {
      this.setData({ room: data, loading: false })
    }).catch(() => {
      this.setData({ loading: false })
      wx.showToast({ title: '加载失败', icon: 'none' })
    })
  },

  loadReservations(id, date) {
    api.getRoomReservations(id, date).then(data => {
      this.setData({ reservations: data })
    }).catch(() => {
      wx.showToast({ title: '加载预约失败', icon: 'none' })
    })
  },

  onDateChange(e) {
    const date = e.detail.value
    this.setData({ selectedDate: date })
    this.loadReservations(this.roomId, date)
  },

  goToReserve() {
    wx.navigateTo({
      url: '/pages/reserve/reserve?id=' + this.roomId + '&date=' + this.data.selectedDate
    })
  }
})
