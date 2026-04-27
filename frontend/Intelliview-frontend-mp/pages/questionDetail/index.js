// questionDetail/index.js
Page({
  data: {
    question: {},
    relatedQuestions: [],
    loading: true,
    error: '',
    isCollected: false,
    showAnswer: false,
    // 刷题统计数据
    studyStats: {
      startTime: 0,
      endTime: 0,
      duration: 0,
      scrollEvents: [],
      viewAnswer: false,
      viewAnswerTime: 0,
      questionId: 0
    }
  },

  onLoad(options) {
    // 初始化刷题统计数据
    const startTime = Date.now();
    const questionId = options.id || 0;
    
    this.setData({
      'studyStats.startTime': startTime,
      'studyStats.questionId': questionId
    });
    
    // 页面滚动监听通过onPageScroll生命周期函数实现
    
    if (options.id) {
      this.loadQuestion(options.id);
    } else {
      this.setData({
        error: '题目ID不存在',
        loading: false
      });
    }
  },

  // 加载题目详情
  loadQuestion(questionId) {
    this.setData({ loading: true, error: '' });
    wx.request({
      url: `${getApp().globalData.apiBaseUrl}/questions/${questionId}`,
      success: (res) => {
        if (res.statusCode === 200 && res.data.code === 200) {
          this.setData({
            question: res.data.data,
            relatedQuestions: res.data.data.relatedQuestions || [],
            loading: false
          });
        } else {
          // 使用模拟数据
          this.setData({
            question: {
              id: questionId,
              title: '说说 Java 中 HashMap 的原理？',
              content: '请详细解释 Java 中 HashMap 的底层实现原理，包括数据结构、哈希冲突解决方法等。',
              answer: '回答重点\n\nHashMap 底层就是一个数组，结合链表和红黑树来解决冲突。\n\n它的工作原理其实很简单，主要说这 3 点:\n\n1) 怎么存\n存一个 Key-Value 时，先算 Key 的 hashCode，然后用 (table.length-1) & hash 算出应该放在数组的哪个下标位置。\n\n如果这个位置已经有值了，就用链表把它们串起来。如果链表长度超过 8，就转换成红黑树。\n\n2) 怎么取\n取的时候，同样先算 Key 的 hashCode，找到数组下标，然后遍历链表或红黑树，通过 equals 方法比较 Key 是否相等。\n\n3) 扩容机制\n当元素个数超过数组容量的 0.75 时，会触发扩容，数组大小变为原来的 2 倍。\n\n扩容时，会重新计算每个元素的位置，把它们放到新的数组里。',
              difficulty: 'medium',
              difficultyLabel: '中等',
              viewCount: 1234,
              categoryName: 'Java',
              relatedQuestions: []
            },
            relatedQuestions: [
              { id: 2, title: 'Java中 ConcurrentHashMap 1.7 和 1.8 之间有什么区别？', difficulty: 'medium', difficultyLabel: '中等' },
              { id: 3, title: '为什么 JDK 1.8 对 HashMap 进行了红黑树的改进？', difficulty: 'medium', difficultyLabel: '中等' },
              { id: 4, title: 'JDK 1.8 对 HashMap 除了红黑树还进行了哪些改进？', difficulty: 'medium', difficultyLabel: '中等' }
            ],
            loading: false
          });
        }
      },
      fail: () => {
        // 使用模拟数据
        this.setData({
          question: {
            id: questionId,
            title: '说说 Java 中 HashMap 的原理？',
            content: '请详细解释 Java 中 HashMap 的底层实现原理，包括数据结构、哈希冲突解决方法等。',
            answer: '回答重点\n\nHashMap 底层就是一个数组，结合链表和红黑树来解决冲突。\n\n它的工作原理其实很简单，主要说这 3 点:\n\n1) 怎么存\n存一个 Key-Value 时，先算 Key 的 hashCode，然后用 (table.length-1) & hash 算出应该放在数组的哪个下标位置。\n\n如果这个位置已经有值了，就用链表把它们串起来。如果链表长度超过 8，就转换成红黑树。\n\n2) 怎么取\n取的时候，同样先算 Key 的 hashCode，找到数组下标，然后遍历链表或红黑树，通过 equals 方法比较 Key 是否相等。\n\n3) 扩容机制\n当元素个数超过数组容量的 0.75 时，会触发扩容，数组大小变为原来的 2 倍。\n\n扩容时，会重新计算每个元素的位置，把它们放到新的数组里。',
            difficulty: 'medium',
            difficultyLabel: '中等',
            viewCount: 1234,
            categoryName: 'Java',
            relatedQuestions: []
          },
          relatedQuestions: [
            { id: 2, title: 'Java中 ConcurrentHashMap 1.7 和 1.8 之间有什么区别？', difficulty: 'medium', difficultyLabel: '中等' },
            { id: 3, title: '为什么 JDK 1.8 对 HashMap 进行了红黑树的改进？', difficulty: 'medium', difficultyLabel: '中等' },
            { id: 4, title: 'JDK 1.8 对 HashMap 除了红黑树还进行了哪些改进？', difficulty: 'medium', difficultyLabel: '中等' }
          ],
          loading: false
        });
      }
    });
  },

  // 收藏题目
  onCollect() {
    if (this.data.isCollected) {
      // 取消收藏
      wx.request({
        url: `${getApp().globalData.apiBaseUrl}/favorites/${this.data.question.id}`,
        method: 'DELETE',
        success: (res) => {
          if (res.statusCode === 200 && res.data.code === 200) {
            this.setData({ isCollected: false });
            wx.showToast({ title: '取消收藏成功', icon: 'success' });
          }
        }
      });
    } else {
      // 添加收藏
      wx.request({
        url: `${getApp().globalData.apiBaseUrl}/favorites`,
        method: 'POST',
        data: { questionId: this.data.question.id },
        success: (res) => {
          if (res.statusCode === 200 && res.data.code === 200) {
            this.setData({ isCollected: true });
            wx.showToast({ title: '收藏成功', icon: 'success' });
          }
        }
      });
    }
  },

  // 分享题目
  onShare() {
    wx.showShareMenu({
      withShareTicket: true,
      menus: ['shareAppMessage', 'shareTimeline']
    });
  },

  // 分享到好友
  onShareAppMessage() {
    return {
      title: this.data.question.title,
      path: `/pages/questionDetail/index?id=${this.data.question.id}`,
      imageUrl: ''
    };
  },

  // 分享到朋友圈
  onShareTimeline() {
    return {
      title: this.data.question.title,
      path: `/pages/questionDetail/index?id=${this.data.question.id}`,
      imageUrl: ''
    };
  },

  // 切换答案显示状态
  toggleAnswer() {
    const showAnswer = !this.data.showAnswer;
    
    // 记录查看答案的时间和状态
    if (showAnswer) {
      const viewAnswerTime = Date.now();
      this.setData({
        'studyStats.viewAnswer': true,
        'studyStats.viewAnswerTime': viewAnswerTime
      });
    }
    
    this.setData({
      showAnswer: showAnswer
    });
  },

  // 页面滚动事件处理
  onPageScroll(e) {
    const scrollData = {
      timestamp: Date.now(),
      scrollTop: e.scrollTop,
      scrollHeight: e.scrollHeight,
      clientHeight: e.clientHeight
    };
    
    // 更新滚动事件数据
    const studyStats = this.data.studyStats;
    studyStats.scrollEvents.push(scrollData);
    this.setData({ studyStats });
  },

  // 页面卸载时发送统计数据
  onUnload() {
    // 计算刷题时长
    const endTime = Date.now();
    const studyStats = this.data.studyStats;
    studyStats.endTime = endTime;
    studyStats.duration = endTime - studyStats.startTime;
    
    // 标记题目为已完成（根据刷题规则：查看答案或刷题时长超过30秒）
    if (studyStats.viewAnswer || studyStats.duration > 30000) {
      this.markQuestionAsCompleted(studyStats.questionId);
    }
    
    // 发送统计数据到后端
    this.sendStudyStats(studyStats);
  },

  // 标记题目为已完成
  markQuestionAsCompleted(questionId) {
    // 从本地存储中获取已完成的题目列表
    const completedQuestions = wx.getStorageSync('completedQuestions') || [];
    
    // 检查题目是否已经标记为完成
    if (!completedQuestions.includes(questionId)) {
      // 添加题目到已完成列表
      completedQuestions.push(questionId);
      wx.setStorageSync('completedQuestions', completedQuestions);
      console.log('题目标记为已完成:', questionId);
    }
  },

  // 发送学习统计数据
  sendStudyStats(stats) {
    // 检查是否有用户登录信息
    const userInfo = wx.getStorageSync('userInfo');
    if (userInfo) {
      wx.request({
        url: `${getApp().globalData.apiBaseUrl}/study-stats`,
        method: 'POST',
        header: {
          'Authorization': `Bearer ${wx.getStorageSync('token')}`
        },
        data: {
          questionId: stats.questionId,
          startTime: stats.startTime,
          endTime: stats.endTime,
          duration: stats.duration,
          viewAnswer: stats.viewAnswer,
          viewAnswerTime: stats.viewAnswerTime,
          scrollEvents: stats.scrollEvents
        },
        success: (res) => {
          if (res.statusCode === 200 && res.data.code === 200) {
            console.log('学习统计数据发送成功');
          }
        },
        fail: () => {
          console.log('学习统计数据发送失败');
        }
      });
    } else {
      // 未登录用户，存储到本地
      const historyStats = wx.getStorageSync('studyStatsHistory') || [];
      historyStats.push(stats);
      wx.setStorageSync('studyStatsHistory', historyStats);
      console.log('未登录用户，学习统计数据已存储到本地');
    }
  }
});