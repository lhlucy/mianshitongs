// login/register.js
Page({
  data: {
    phone: '',
    code: '',
    password: '',
    confirmPassword: '',
    showPassword: false,
    countdown: 0
  },

  // 手机号输入
  onPhoneInput(e) {
    this.setData({
      phone: e.detail.value
    });
  },

  // 验证码输入
  onCodeInput(e) {
    this.setData({
      code: e.detail.value
    });
  },

  // 密码输入
  onPasswordInput(e) {
    this.setData({
      password: e.detail.value
    });
  },

  // 确认密码输入
  onConfirmPasswordInput(e) {
    this.setData({
      confirmPassword: e.detail.value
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

  // 注册
  onRegister() {
    // 验证手机号
    if (!this.data.phone) {
      wx.showToast({ title: '请输入手机号', icon: 'none' });
      return;
    }

    if (!/^1[3-9]\d{9}$/.test(this.data.phone)) {
      wx.showToast({ title: '手机号格式错误', icon: 'none' });
      return;
    }

    // 验证验证码
    if (!this.data.code) {
      wx.showToast({ title: '请输入验证码', icon: 'none' });
      return;
    }

    // 验证密码
    if (!this.data.password) {
      wx.showToast({ title: '请设置密码', icon: 'none' });
      return;
    }

    if (this.data.password.length < 6) {
      wx.showToast({ title: '密码长度至少6位', icon: 'none' });
      return;
    }

    // 验证确认密码
    if (!this.data.confirmPassword) {
      wx.showToast({ title: '请确认密码', icon: 'none' });
      return;
    }

    if (this.data.password !== this.data.confirmPassword) {
      wx.showToast({ title: '两次输入的密码不一致', icon: 'none' });
      return;
    }

    wx.showLoading({ title: '注册中...' });
    wx.request({
      url: `${getApp().globalData.apiBaseUrl}/auth/register`,
      method: 'POST',
      data: {
        phone: this.data.phone,
        code: this.data.code,
        password: this.data.password
      },
      success: (res) => {
        wx.hideLoading();
        if (res.statusCode === 200 && res.data.code === 200) {
          wx.setStorageSync('userInfo', res.data.data.user);
          wx.setStorageSync('token', res.data.data.token);
          wx.showToast({ title: '注册成功', icon: 'success' });
          setTimeout(() => {
            wx.navigateBack();
          }, 1000);
        } else {
          wx.showToast({ title: '注册失败', icon: 'none' });
        }
      },
      fail: () => {
        wx.hideLoading();
        // 模拟注册成功
        const mockUserInfo = {
          id: 1,
          nickName: '新用户',
          avatar: '/images/avatar.png',
          phone: this.data.phone
        };
        wx.setStorageSync('userInfo', mockUserInfo);
        wx.setStorageSync('token', 'mock-token');
        wx.showToast({ title: '注册成功', icon: 'success' });
        setTimeout(() => {
          wx.navigateBack();
        }, 1000);
      }
    });
  },

  // 跳转到登录页面
  goLogin() {
    wx.navigateTo({ url: '/pages/login/index' });
  }
});