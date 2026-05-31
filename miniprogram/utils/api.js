const BASE_URL = 'http://127.0.0.1:8000'

function request(url, method, data) {
  return new Promise((resolve, reject) => {
    wx.request({
      url: BASE_URL + url,
      method: method,
      data: data,
      header: {
        'content-type': 'application/json'
      },
      success(res) {
        if (res.statusCode >= 200 && res.statusCode < 300) {
          resolve(res.data)
        } else {
          reject(res.data)
        }
      },
      fail(err) {
        reject(err)
      }
    })
  })
}

function wxLogin(code, nickName, avatarUrl) {
  return request('/api/wx-login/', 'POST', {
    code,
    nick_name: nickName,
    avatar_url: avatarUrl
  })
}

function getUserInfo(openid) {
  return request('/api/user/?openid=' + openid, 'GET')
}

function updateUserInfo(data) {
  return request('/api/user/update/', 'POST', data)
}

function getRooms() {
  return request('/api/rooms/', 'GET')
}

function getRoomDetail(id) {
  return request('/api/rooms/' + id + '/', 'GET')
}

function getRoomReservations(id, date) {
  let url = '/api/rooms/' + id + '/reservations/'
  if (date) {
    url += '?date=' + date
  }
  return request(url, 'GET')
}

function createReservation(data) {
  return request('/api/reservations/create/', 'POST', data)
}

function getReservations(openid, status) {
  let url = '/api/reservations/'
  const params = []
  if (openid) {
    params.push('openid=' + encodeURIComponent(openid))
  }
  if (status) {
    params.push('status=' + status)
  }
  if (params.length > 0) {
    url += '?' + params.join('&')
  }
  return request(url, 'GET')
}

function getPendingReservations(openid) {
  let url = '/api/reservations/pending/'
  if (openid) {
    url += '?openid=' + encodeURIComponent(openid)
  }
  return request(url, 'GET')
}

function approveReservation(id, action, reason) {
  return request('/api/reservations/' + id + '/approve/', 'POST', {
    action,
    reason: reason || ''
  })
}

function cancelReservation(id) {
  return request('/api/reservations/' + id + '/cancel/', 'POST')
}

module.exports = {
  wxLogin,
  getUserInfo,
  updateUserInfo,
  getRooms,
  getRoomDetail,
  getRoomReservations,
  createReservation,
  getReservations,
  getPendingReservations,
  approveReservation,
  cancelReservation
}
