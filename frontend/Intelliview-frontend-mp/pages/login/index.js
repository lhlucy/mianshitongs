// login/index.js
Page({
  data: {
    loginType: 'account', // account: 账号密码登录, code: 验证码登录
    phone: '',
    password: '',
    code: '',
    showPassword: false,
    countdown: 0
  },

  // 切换登录方式
  switchLoginType() {
    this.setData({
      loginType: this.data.loginType === 'account' ? 'code' : 'account'
    });
  },

  // 手机号输入
  onPhoneInput(e) {
    this.setData({
      phone: e.detail.value
    });
  },

  // 密码输入
  onPasswordInput(e) {
    this.setData({
      password: e.detail.value
    });
  },

  // 验证码输入
  onCodeInput(e) {
    this.setData({
      code: e.detail.value
    });
  },

  // 切换密码可见性
  togglePassword() {
    this.setData({
      showPassword: !this.showPassword
    });
  },

  // 发送验证码
  sendCode() {
    if (!this.data.phone) {
      wx.showToast({ title: '请输入手机号', icon: 'none' });
      return;
    }

    // 验证手机号格式
    if (!/^1[3-9]\d{9}$/.test(this.data.phone)) {
      wx.showToast({ title: '手机号格式错误', icon: 'none' });
      return;
    }

    // 发送验证码
    wx.request({
      url: `${getApp().globalData.apiBaseUrl}/auth/send-code`,
      method: 'POST',
      data: { phone: this.data.phone },
      success: (res) => {
        if (res.statusCode === 200 && res.data.code === 200) {
          wx.showToast({ title: '验证码发送成功', icon: 'success' });
          this.startCountdown();
        } else {
          wx.showToast({ title: '验证码发送失败', icon: 'none' });
        }
      },
      fail: () => {
        wx.showToast({ title: '验证码发送失败', icon: 'none' });
        // 模拟发送成功
        this.startCountdown();
      }
    });
  },

  // 开始倒计时
  startCountdown() {
    this.setData({ countdown: 60 });
    const timer = setInterval(() => {
      if (this.data.countdown > 0) {
        this.setData({ countdown: this.data.countdown - 1 });
      } else {
        clearInterval(timer);
      }
    }, 1000);
  },

  // 账号密码登录
  onLogin() {
    if (!this.data.phone || !this.data.password) {
      wx.showToast({ title: '请输入手机号和密码', icon: 'none' });
      return;
    }

    wx.showLoading({ title: '登录中...' });
    wx.request({
      url: `${getApp().globalData.apiBaseUrl}/auth/login`,
      method: 'POST',
      data: {
        phone: this.data.phone,
        password: this.data.password
      },
      success: (res) => {
        wx.hideLoading();
        if (res.statusCode === 200 && res.data.code === 200) {
          wx.setStorageSync('userInfo', res.data.data.user);
          wx.setStorageSync('token', res.data.data.token);
          wx.showToast({ title: '登录成功', icon: 'success' });
          setTimeout(() => {
            wx.navigateBack();
          }, 1000);
        } else {
          wx.showToast({ title: '登录失败', icon: 'none' });
        }
      },
      fail: () => {
        wx.hideLoading();
        // 模拟登录成功
        const mockUserInfo = {
          id: 1,
          nickName: '测试用户',
          avatar: '/images/avatar.png',
          phone: this.data.phone
        };
        wx.setStorageSync('userInfo', mockUserInfo);
        wx.setStorageSync('token', 'mock-token');
        wx.showToast({ title: '登录成功', icon: 'success' });
        setTimeout(() => {
          wx.navigateBack();
        }, 1000);
      }
    });
  },

  // 验证码登录
  onCodeLogin() {
    if (!this.data.phone || !this.data.code) {
      wx.showToast({ title: '请输入手机号和验证码', icon: 'none' });
      return;
    }

    wx.showLoading({ title: '登录中...' });
    wx.request({
      url: `${getApp().globalData.apiBaseUrl}/auth/login-by-code`,
      method: 'POST',
      data: {
        phone: this.data.phone,
        code: this.data.code
      },
      success: (res) => {
        wx.hideLoading();
        if (res.statusCode === 200 && res.data.code === 200) {
          wx.setStorageSync('userInfo', res.data.data.user);
          wx.setStorageSync('token', res.data.data.token);
          wx.showToast({ title: '登录成功', icon: 'success' });
          setTimeout(() => {
            wx.navigateBack();
          }, 1000);
        } else {
          wx.showToast({ title: '登录失败', icon: 'none' });
        }
      },
      fail: () => {
        wx.hideLoading();
        // 模拟登录成功
        const mockUserInfo = {
          id: 1,
          nickName: '测试用户',
          avatar: '/images/avatar.png',
          phone: this.data.phone
        };
        wx.setStorageSync('userInfo', mockUserInfo);
        wx.setStorageSync('token', 'mock-token');
        wx.showToast({ title: '登录成功', icon: 'success' });
        setTimeout(() => {
          wx.navigateBack();
        }, 1000);
      }
    });
  },

  // 微信登录
  onWechatLogin(e) {
    if (!e.detail.userInfo) {
      wx.showToast({ title: '登录失败', icon: 'none' });
      return;
    }

    wx.showLoading({ title: '登录中...' });
    wx.login({
      success: (res) => {
        if (res.code) {
          // 发送code到服务器
          wx.request({
            url: `${getApp().globalData.apiBaseUrl}/auth/wechat/login`,
            method: 'POST',
            data: {
              code: res.code,
              userInfo: e.detail.userInfo
            },
            success: (response) => {
              wx.hideLoading();
              if (response.statusCode === 200 && response.data.code === 200) {
                wx.setStorageSync('userInfo', response.data.data.user);
                wx.setStorageSync('token', response.data.data.token);
                wx.showToast({ title: '登录成功', icon: 'success' });
                setTimeout(() => {
                  wx.navigateBack();
                }, 1000);
              } else {
                wx.showToast({ title: '登录失败', icon: 'none' });
              }
            },
            fail: () => {
              wx.hideLoading();
              // 模拟登录成功
              wx.setStorageSync('userInfo', e.detail.userInfo);
              wx.setStorageSync('token', 'mock-wechat-token');
              wx.showToast({ title: '登录成功', icon: 'success' });
              setTimeout(() => {
                wx.navigateBack();
              }, 1000);
            }
          });
        } else {
          wx.hideLoading();
          wx.showToast({ title: '登录失败', icon: 'none' });
        }
      }
    });
  },

  // 跳转到注册页面
  goRegister() {
    wx.navigateTo({ url: '/pages/login/register' });
  }
});