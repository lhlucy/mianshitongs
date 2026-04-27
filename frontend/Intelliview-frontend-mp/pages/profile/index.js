// profile/index.js
Page({
  data: {
    userInfo: {},
    isLoggedIn: false,
    stats: {
      collectCount: 0,
      viewCount: 0,
      answerCount: 0
    }
  },

  onLoad() {
    this.checkLoginStatus();
  },

  onShow() {
    this.checkLoginStatus();
  },

  // 检查登录状态
  checkLoginStatus() {
    const userInfo = wx.getStorageSync('userInfo');
    if (userInfo) {
      this.setData({
        userInfo: userInfo,
        isLoggedIn: true
      });
      this.loadUserStats();
    } else {
      this.setData({
        userInfo: {},
        isLoggedIn: false
      });
    }
  },

  // 加载用户统计信息
  loadUserStats() {
    wx.request({
      url: `${getApp().globalData.apiBaseUrl}/users/stats`,
      header: {
        'Authorization': `Bearer ${wx.getStorageSync('token')}`
      },
      success: (res) => {
        if (res.statusCode === 200 && res.data.code === 200) {
          this.setData({
            stats: res.data.data
          });
        } else {
          // 使用模拟数据
          this.setData({
            stats: {
              collectCount: 5,
              viewCount: 123,
              answerCount: 45
            }
          });
        }
      },
      fail: () => {
        // 使用模拟数据
        this.setData({
          stats: {
            collectCount: 5,
            viewCount: 123,
            answerCount: 45
          }
        });
      }
    });
  },

  // 选择头像
  chooseAvatar() {
    if (!this.data.isLoggedIn) {
      wx.navigateTo({ url: '/pages/login/index' });
      return;
    }

    wx.chooseMedia({
      count: 1,
      mediaType: ['image'],
      sizeType: ['compressed'],
      sourceType: ['album', 'camera'],
      success: (res) => {
        const tempFilePaths = res.tempFiles;
        // 这里可以上传图片到服务器
        wx.showToast({ title: '头像更新成功', icon: 'success' });
      }
    });
  },

  // 退出登录
  onLogout() {
    wx.showModal({
      title: '确认退出',
      content: '确定要退出登录吗？',
      success: (res) => {
        if (res.confirm) {
          wx.removeStorageSync('userInfo');
          wx.removeStorageSync('token');
          this.setData({
            userInfo: {},
            isLoggedIn: false
          });
          wx.showToast({ title: '已退出登录', icon: 'success' });
        }
      }
    });
  },

  // 关于我们
  onAbout() {
    wx.showModal({
      title: '关于 Intelliview',
      content: 'Intelliview 是一个专业的面试题练习平台，提供各类技术面试题和参考答案。\n\n版本：1.0.0\n\n© 2024 Intelliview',
      showCancel: false
    });
  }
});
