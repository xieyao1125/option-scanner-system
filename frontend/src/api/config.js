import request from './request'

export const getSystemConfigs = () => {
  return request({
    url: '/config/system',
    method: 'get'
  })
}

export const updateSystemConfig = (key, value) => {
  return request({
    url: `/config/system/${key}`,
    method: 'put',
    params: { value }
  })
}

export const getNotificationConfigs = () => {
  return request({
    url: '/config/notifications',
    method: 'get'
  })
}

export const createNotificationConfig = (data) => {
  return request({
    url: '/config/notifications',
    method: 'post',
    data
  })
}

export const updateNotificationConfig = (id, data) => {
  return request({
    url: `/config/notifications/${id}`,
    method: 'put',
    data
  })
}

export const deleteNotificationConfig = (id) => {
  return request({
    url: `/config/notifications/${id}`,
    method: 'delete'
  })
}
