// questionBank/index.js
Page({
  data: {
    categories: [],
    activeCategory: 0,
    banks: [],
    bankId: null,
    currentBank: {},
    questions: [],
    loading: false,
    page: 1,
    size: 10
  },

  onLoad(options) {
    this.setData({
      bankId: options.id || null
    });
    this.loadCategories();
    if (options.id) {
      this.loadBankDetail(options.id);
      this.loadQuestions(options.id);
    } else {
      this.loadBanks();
    }
  },

  onShow() {
    // 页面显示时的处理
    if (!this.data.categories.length) {
      this.loadCategories();
    }
    
    // 获取当前页面的URL参数，处理从首页跳转过来的情况
    const pages = getCurrentPages();
    const currentPage = pages[pages.length - 1];
    const options = currentPage.options;
    
    if (options.id) {
      const bankId = options.id;
      if (bankId !== this.data.bankId) {
        this.setData({
          bankId: bankId,
          questions: [],
          page: 1
        });
        this.loadBankDetail(bankId);
        this.loadQuestions(bankId);
      }
    } else if (!this.data.bankId) {
      if (!this.data.banks.length) {
        this.loadBanks();
      }
    } else {
      // 如果已经有bankId，重新加载数据确保最新
      this.loadBankDetail(this.data.bankId);
      // 重新加载题目列表，显示最新的完成状态
      this.setData({ page: 1, questions: [] });
      this.loadQuestions(this.data.bankId);
    }
  },

  // 加载分类
  loadCategories() {
    wx.request({
      url: `${getApp().globalData.apiBaseUrl}/categories`,
      success: (res) => {
        if (res.statusCode === 200 && res.data.code === 200) {
          this.setData({
            categories: [{ id: 0, name: '全部' }, ...res.data.data]
          });
        } else {
          // 使用模拟数据
          this.setData({
            categories: [
              { id: 0, name: '全部' },
              { id: 1, name: '前端开发' },
              { id: 2, name: '后端开发' },
              { id: 3, name: '移动开发' },
              { id: 4, name: '算法题' }
            ]
          });
        }
      },
      fail: () => {
        // 使用模拟数据
        this.setData({
          categories: [
            { id: 0, name: '全部' },
            { id: 1, name: '前端开发' },
            { id: 2, name: '后端开发' },
            { id: 3, name: '移动开发' },
            { id: 4, name: '算法题' }
          ]
        });
      }
    });
  },

  // 加载题库列表
  loadBanks() {
    this.setData({ loading: true });
    wx.request({
      url: `${getApp().globalData.apiBaseUrl}/categories`,
      data: {
        categoryId: this.data.activeCategory || null,
        page: this.data.page,
        size: this.data.size
      },
      success: (res) => {
        if (res.statusCode === 200 && res.data.code === 200) {
          this.setData({
            banks: this.data.page === 1 ? res.data.data : [...this.data.banks, ...res.data.data],
            loading: false
          });
        } else {
          // 使用模拟数据
          const allBanks = [
            { id: 1, name: '前端开发基础', description: '前端开发核心知识点', questionCount: 120, viewCount: 1234, categoryName: '前端开发' },
            { id: 2, name: 'JavaScript高级', description: 'JavaScript进阶知识点', questionCount: 80, viewCount: 987, categoryName: '前端开发' },
            { id: 3, name: 'Java后端', description: 'Java后端开发知识点', questionCount: 98, viewCount: 2345, categoryName: '后端开发' },
            { id: 4, name: '算法基础', description: '常见算法题', questionCount: 150, viewCount: 3456, categoryName: '算法题' },
            { id: 5, name: 'iOS开发', description: 'iOS移动开发知识点', questionCount: 75, viewCount: 876, categoryName: '移动开发' },
            { id: 6, name: 'Android开发', description: 'Android移动开发知识点', questionCount: 85, viewCount: 1023, categoryName: '移动开发' }
          ];
          
          // 根据当前选择的分类筛选题库
          let filteredBanks = allBanks;
          const activeCategory = this.data.activeCategory;
          if (activeCategory === 1) {
            filteredBanks = allBanks.filter(bank => bank.categoryName === '前端开发');
          } else if (activeCategory === 2) {
            filteredBanks = allBanks.filter(bank => bank.categoryName === '后端开发');
          } else if (activeCategory === 3) {
            filteredBanks = allBanks.filter(bank => bank.categoryName === '移动开发');
          } else if (activeCategory === 4) {
            filteredBanks = allBanks.filter(bank => bank.categoryName === '算法题');
          }
          
          this.setData({
            banks: filteredBanks,
            loading: false
          });
        }
      },
      fail: () => {
        // 使用模拟数据
        const allBanks = [
          { id: 1, name: '前端开发基础', description: '前端开发核心知识点', questionCount: 120, viewCount: 1234, categoryName: '前端开发' },
          { id: 2, name: 'JavaScript高级', description: 'JavaScript进阶知识点', questionCount: 80, viewCount: 987, categoryName: '前端开发' },
          { id: 3, name: 'Java后端', description: 'Java后端开发知识点', questionCount: 98, viewCount: 2345, categoryName: '后端开发' },
          { id: 4, name: '算法基础', description: '常见算法题', questionCount: 150, viewCount: 3456, categoryName: '算法题' },
          { id: 5, name: 'iOS开发', description: 'iOS移动开发知识点', questionCount: 75, viewCount: 876, categoryName: '移动开发' },
          { id: 6, name: 'Android开发', description: 'Android移动开发知识点', questionCount: 85, viewCount: 1023, categoryName: '移动开发' }
        ];
        
        // 根据当前选择的分类筛选题库
        let filteredBanks = allBanks;
        const activeCategory = this.data.activeCategory;
        if (activeCategory === 1) {
          filteredBanks = allBanks.filter(bank => bank.categoryName === '前端开发');
        } else if (activeCategory === 2) {
          filteredBanks = allBanks.filter(bank => bank.categoryName === '后端开发');
        } else if (activeCategory === 3) {
          filteredBanks = allBanks.filter(bank => bank.categoryName === '移动开发');
        } else if (activeCategory === 4) {
          filteredBanks = allBanks.filter(bank => bank.categoryName === '算法题');
        }
        
        this.setData({
          banks: filteredBanks,
          loading: false
        });
      }
    });
  },

  // 加载题库详情
  loadBankDetail(bankId) {
    wx.request({
      url: `${getApp().globalData.apiBaseUrl}/categories/${bankId}`,
      success: (res) => {
        if (res.statusCode === 200 && res.data.code === 200) {
          this.setData({
            currentBank: res.data.data
          });
        } else {
          // 使用模拟数据
          this.setData({
            currentBank: {
              id: bankId,
              name: '前端开发基础',
              description: '前端开发核心知识点，包括HTML、CSS、JavaScript等基础内容',
              questionCount: 120,
              viewCount: 1234,
              categoryName: '前端开发'
            }
          });
        }
      },
      fail: () => {
        // 使用模拟数据
        this.setData({
          currentBank: {
            id: bankId,
            name: '前端开发基础',
            description: '前端开发核心知识点，包括HTML、CSS、JavaScript等基础内容',
            questionCount: 120,
            viewCount: 1234,
            categoryName: '前端开发'
          }
        });
      }
    });
  },

  // 加载题目列表
  loadQuestions(bankId) {
    this.setData({ loading: true });
    wx.request({
      url: `${getApp().globalData.apiBaseUrl}/questions`,
      data: {
        categoryId: bankId,
        page: this.data.page,
        size: this.data.size
      },
      success: (res) => {
        if (res.statusCode === 200 && res.data.code === 200) {
          this.setData({
            questions: this.data.page === 1 ? res.data.data : [...this.data.questions, ...res.data.data],
            loading: false
          });
        } else {
          // 使用模拟数据
          // 获取已完成的题目列表
          const completedQuestions = wx.getStorageSync('completedQuestions') || [];
          
          // 生成题目数据并更新completed状态
          const questionsData = [
            { id: 1, title: '说说 Java 中 HashMap 的原理？', difficulty: 'medium', difficultyLabel: '中等', viewCount: 1234 },
            { id: 2, title: 'Java中 ConcurrentHashMap 1.7 和 1.8 之间有什么区别？', difficulty: 'medium', difficultyLabel: '中等', viewCount: 987 },
            { id: 3, title: '为什么 JDK 1.8 对 HashMap 进行了红黑树的改进？', difficulty: 'medium', difficultyLabel: '中等', viewCount: 2345 },
            { id: 4, title: 'JDK 1.8 对 HashMap 除了红黑树还进行了哪些改进？', difficulty: 'medium', difficultyLabel: '中等', viewCount: 1876 },
            { id: 5, title: 'Java 中有哪些集合类？请简单介绍', difficulty: 'easy', difficultyLabel: '简单', viewCount: 1543 },
            { id: 6, title: 'MySQL 索引的最左前缀匹配原则是什么？', difficulty: 'easy', difficultyLabel: '简单', viewCount: 1678 },
            { id: 7, title: '数据库的脏读、不可重复读和幻读分别是什么？', difficulty: 'medium', difficultyLabel: '中等', viewCount: 1987 },
            { id: 8, title: 'MySQL 的存储引擎有哪些？它们之间有什么区别？', difficulty: 'medium', difficultyLabel: '中等', viewCount: 2134 },
            { id: 9, title: 'MySQL 的覆盖索引是什么？', difficulty: 'medium', difficultyLabel: '中等', viewCount: 1789 }
          ].map(item => ({
            ...item,
            completed: completedQuestions.includes(item.id.toString()) || completedQuestions.includes(item.id)
          }));
          
          this.setData({
            questions: questionsData,
            loading: false
          });
        }
      },
      fail: () => {
        // 使用模拟数据
        // 获取已完成的题目列表
        const completedQuestions = wx.getStorageSync('completedQuestions') || [];
        
        // 生成题目数据并更新completed状态
        const questionsData = [
          { id: 1, title: '说说 Java 中 HashMap 的原理？', difficulty: 'medium', difficultyLabel: '中等', viewCount: 1234 },
          { id: 2, title: 'Java中 ConcurrentHashMap 1.7 和 1.8 之间有什么区别？', difficulty: 'medium', difficultyLabel: '中等', viewCount: 987 },
          { id: 3, title: '为什么 JDK 1.8 对 HashMap 进行了红黑树的改进？', difficulty: 'medium', difficultyLabel: '中等', viewCount: 2345 },
          { id: 4, title: 'JDK 1.8 对 HashMap 除了红黑树还进行了哪些改进？', difficulty: 'medium', difficultyLabel: '中等', viewCount: 1876 },
          { id: 5, title: 'Java 中有哪些集合类？请简单介绍', difficulty: 'easy', difficultyLabel: '简单', viewCount: 1543 },
          { id: 6, title: 'MySQL 索引的最左前缀匹配原则是什么？', difficulty: 'easy', difficultyLabel: '简单', viewCount: 1678 },
          { id: 7, title: '数据库的脏读、不可重复读和幻读分别是什么？', difficulty: 'medium', difficultyLabel: '中等', viewCount: 1987 },
          { id: 8, title: 'MySQL 的存储引擎有哪些？它们之间有什么区别？', difficulty: 'medium', difficultyLabel: '中等', viewCount: 2134 },
          { id: 9, title: 'MySQL 的覆盖索引是什么？', difficulty: 'medium', difficultyLabel: '中等', viewCount: 1789 }
        ].map(item => ({
          ...item,
          completed: completedQuestions.includes(item.id.toString()) || completedQuestions.includes(item.id)
        }));
        
        this.setData({
          questions: questionsData,
          loading: false
        });
      }
    });
  },

  // 切换分类
  switchCategory(e) {
    const categoryId = e.currentTarget.dataset.id;
    this.setData({
      activeCategory: categoryId,
      page: 1,
      banks: []
    });
    this.loadBanks();
  },

  // 进入题库
  enterBank(e) {
    const bankId = e.currentTarget.dataset.id;
    this.setData({
      bankId: bankId,
      questions: [],
      page: 1
    });
    this.loadBankDetail(bankId);
    this.loadQuestions(bankId);
  },

  // 加载更多
  onReachBottom() {
    if (!this.data.loading) {
      this.setData({
        page: this.data.page + 1
      });
      if (this.data.bankId) {
        this.loadQuestions(this.data.bankId);
      } else {
        this.loadBanks();
      }
    }
  },

  // 返回上一页
  goBack() {
    if (this.data.bankId) {
      // 如果是从首页进入的，返回首页
      this.setData({
        bankId: null,
        questions: [],
        page: 1
      });
      this.loadBanks();
    } else {
      // 否则返回上一页
      wx.navigateBack();
    }
  },

  // 在线测试
  onOnlineTest() {
    wx.showToast({ title: '在线测试功能开发中', icon: 'none' });
  },

  // 开始刷题
  onStartPractice() {
    if (this.data.questions.length > 0) {
      wx.navigateTo({
        url: `/pages/questionDetail/index?id=${this.data.questions[0].id}`
      });
    }
  }
});