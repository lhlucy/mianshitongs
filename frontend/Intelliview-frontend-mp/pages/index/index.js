// index.js
Page({
  data: {
    bankCategories: [],
    filteredCategories: [],
    searchValue: '',
    selectedTab: '热门',
    loading: false
  },

  onLoad() {
    this.loadBankCategories();
  },

  onShow() {
    // 页面显示时可以重新加载数据，确保数据实时性
    if (!this.data.bankCategories.length) {
      this.loadBankCategories();
    }
  },

  // 加载题库分类
  loadBankCategories() {
    wx.request({
      url: `${getApp().globalData.apiBaseUrl}/categories/all`,
      success: (res) => {
        if (res.statusCode === 200 && res.data.code === 200) {
          this.setData({
            bankCategories: res.data.data,
            filteredCategories: res.data.data
          });
        } else {
          // 使用模拟数据
          const mockData = [
            { id: 1, name: 'Java热题', icon: '🔥', category: 'Java' },
            { id: 2, name: 'Java基础', icon: '☕', category: 'Java' },
            { id: 3, name: 'Java集合', icon: '📚', category: 'Java' },
            { id: 4, name: 'Java并发', icon: '⚡', category: 'Java' },
            { id: 5, name: 'Java虚拟机', icon: '🖥️', category: 'Java' },
            { id: 6, name: 'MySQL', icon: '🗃️', category: '后端' },
            { id: 7, name: 'Redis', icon: '🔴', category: '后端' },
            { id: 8, name: 'AI大模型原理和应用', icon: '🤖', category: '后端' },
            { id: 9, name: 'Spring', icon: '🌱', category: '后端' },
            { id: 10, name: 'SpringBoot', icon: '🌿', category: '后端' },
            { id: 11, name: 'SpringCloud', icon: '☁️', category: '后端' },
            { id: 12, name: '操作系统', icon: '💻', category: '后端' },
            { id: 13, name: '计算机网络', icon: '🌐', category: '后端' },
            { id: 14, name: '后端系统设计', icon: '📝', category: '后端' },
            { id: 15, name: '后端场景', icon: '🧩', category: '后端' },
            { id: 16, name: '消息队列', icon: '💬', category: '后端' },
            { id: 17, name: '设计模式', icon: '📋', category: '后端' },
            { id: 18, name: 'Netty', icon: '🔌', category: '后端' },
            { id: 19, name: 'Go基础', icon: '🐹', category: '后端' },
            { id: 20, name: 'C++基础', icon: '++', category: '后端' }
          ];
          this.setData({
            bankCategories: mockData,
            filteredCategories: mockData
          });
        }
      },
      fail: () => {
        // 使用模拟数据
        const mockData = [
          { id: 1, name: 'Java热题', icon: '🔥', category: 'Java' },
          { id: 2, name: 'Java基础', icon: '☕', category: 'Java' },
          { id: 3, name: 'Java集合', icon: '📚', category: 'Java' },
          { id: 4, name: 'Java并发', icon: '⚡', category: 'Java' },
          { id: 5, name: 'Java虚拟机', icon: '🖥️', category: 'Java' },
          { id: 6, name: 'MySQL', icon: '🗃️', category: '后端' },
          { id: 7, name: 'Redis', icon: '🔴', category: '后端' },
          { id: 8, name: 'AI大模型原理和应用', icon: '🤖', category: '后端' },
          { id: 9, name: 'Spring', icon: '🌱', category: '后端' },
          { id: 10, name: 'SpringBoot', icon: '🌿', category: '后端' },
          { id: 11, name: 'SpringCloud', icon: '☁️', category: '后端' },
          { id: 12, name: '操作系统', icon: '💻', category: '后端' },
          { id: 13, name: '计算机网络', icon: '🌐', category: '后端' },
          { id: 14, name: '后端系统设计', icon: '📝', category: '后端' },
          { id: 15, name: '后端场景', icon: '🧩', category: '后端' },
          { id: 16, name: '消息队列', icon: '💬', category: '后端' },
          { id: 17, name: '设计模式', icon: '📋', category: '后端' },
          { id: 18, name: 'Netty', icon: '🔌', category: '后端' },
          { id: 19, name: 'Go基础', icon: '🐹', category: '后端' },
          { id: 20, name: 'C++基础', icon: '++', category: '后端' }
        ];
        this.setData({
          bankCategories: mockData,
          filteredCategories: mockData
        });
      }
    });
  },

  // 分类标签点击事件
  onTabClick(e) {
    const tab = e.currentTarget.dataset.item;
    this.setData({ selectedTab: tab });
    
    // 根据选中的标签过滤分类
    let filtered = [];
    if (tab === '热门') {
      filtered = this.data.bankCategories;
    } else if (tab === 'Java') {
      filtered = this.data.bankCategories.filter(item => item.category === 'Java');
    } else if (tab === '后端') {
      filtered = this.data.bankCategories.filter(item => item.category === '后端');
    } else if (tab === '前端') {
      // 模拟前端分类数据
      filtered = [
        { id: 21, name: 'HTML/CSS', icon: '🌐', category: '前端' },
        { id: 22, name: 'JavaScript', icon: '⚡', category: '前端' },
        { id: 23, name: 'React', icon: '⚛️', category: '前端' },
        { id: 24, name: 'Vue', icon: '🟢', category: '前端' }
      ];
    } else if (tab === 'Python') {
      // 模拟Python分类数据
      filtered = [
        { id: 25, name: 'Python基础', icon: '🐍', category: 'Python' },
        { id: 26, name: 'Django', icon: '🎯', category: 'Python' },
        { id: 27, name: 'Flask', icon: '⚗️', category: 'Python' }
      ];
    } else if (tab === '校招热题') {
      // 模拟校招热题数据
      filtered = [
        { id: 28, name: '算法题', icon: '📊', category: '校招热题' },
        { id: 29, name: '系统设计', icon: '📋', category: '校招热题' },
        { id: 30, name: '行为面试', icon: '💬', category: '校招热题' }
      ];
    } else if (tab === '公司题库') {
      // 模拟公司题库数据
      filtered = [
        { id: 31, name: '字节跳动', icon: '🔴', category: '公司题库' },
        { id: 32, name: '阿里巴巴', icon: '🐅', category: '公司题库' },
        { id: 33, name: '腾讯', icon: '🐧', category: '公司题库' }
      ];
    } else if (tab === '更多') {
      filtered = this.data.bankCategories;
    }
    
    this.setData({ filteredCategories: filtered });
  },

  // 搜索输入
  onSearchInput(e) {
    this.setData({
      searchValue: e.detail.value
    });
  },

  // 搜索
  onSearch() {
    if (this.data.searchValue.trim()) {
      wx.navigateTo({
        url: `/pages/questionBank/index?keyword=${this.data.searchValue}`
      });
    }
  }
});