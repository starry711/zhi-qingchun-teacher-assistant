<template>
  <div class="zyyo-filter"></div>
  <div class="zyyo-main">
    <div class="zyyo-left">
      <div class="logo" :style="{ backgroundImage: `url(${touxiangImg})` }"></div>
      <div class="left-div left-des">
        <div class="left-des-item">
          <svg t="1705773709627" class="icon" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg" p-id="1478">
            <path d="M512 249.976471c-99.388235 0-180.705882 81.317647-180.705882 180.705882s81.317647 180.705882 180.705882 180.705882 180.705882-81.317647 180.705882-180.705882-81.317647-180.705882-180.705882-180.705882z m0 301.17647c-66.258824 0-120.470588-54.211765-120.470588-120.470588s54.211765-120.470588 120.470588-120.470588 120.470588 54.211765 120.470588 120.470588-54.211765 120.470588-120.470588 120.470588z" p-id="1479"></path>
            <path d="M512 39.152941c-216.847059 0-391.529412 174.682353-391.529412 391.529412 0 349.364706 391.529412 572.235294 391.529412 572.235294s391.529412-222.870588 391.529412-572.235294c0-216.847059-174.682353-391.529412-391.529412-391.529412z m0 891.482353C424.658824 873.411765 180.705882 686.682353 180.705882 430.682353c0-183.717647 147.576471-331.294118 331.294118-331.294118s331.294118 147.576471 331.294118 331.294118c0 256-243.952941 442.729412-331.294118 499.952941z" p-id="1480"></path>
          </svg>
          China-Yantai
        </div>
        <div class="left-des-item">
          <svg t="1705773906032" class="icon" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg" p-id="2474">
            <path d="M729.6 234.666667H294.4V157.866667a51.2 51.2 0 0 1 51.2-51.2h332.8a51.2 51.2 0 0 1 51.2 51.2v76.8z m179.2 51.2a51.2 51.2 0 0 1 51.2 51.2v512a51.2 51.2 0 0 1-51.2 51.2H115.2a51.2 51.2 0 0 1-51.2-51.2v-512a51.2 51.2 0 0 1 51.2-51.2h793.557333z m-768 172.032c0 16.384 13.312 29.696 29.696 29.696h683.008a29.696 29.696 0 1 0 0-59.392H170.410667a29.696 29.696 0 0 0-29.696 29.696z m252.416 118.784c0 16.384 13.312 29.696 29.696 29.696h178.176a29.696 29.696 0 1 0 0-59.392H422.912a29.738667 29.738667 0 0 0-29.696 29.696z" p-id="2475"></path>
          </svg>
          线上教师助手
        </div>
      </div>
      <div class="left-div left-tag">
          <router-link v-if="canAccessStudentFeatures" to="/code-review" class="left-tag-item">代码批改</router-link>
          <router-link v-if="canAccessStudentFeatures" to="/intelligent-quiz" class="left-tag-item">智能组卷</router-link>
          <router-link v-if="canAccessAllFeatures" to="/score-analysis" class="left-tag-item">成绩分析</router-link>
          <router-link v-if="canAccessAllFeatures" to="/intelligent-correction" class="left-tag-item">智能批改</router-link>
          <router-link v-if="canAccessStudentFeatures" to="/prompt-arena" class="left-tag-item">提示词竞技场</router-link>
          <router-link v-if="canAccessStudentFeatures" to="/digital-study-assistant" class="left-tag-item">数字人学助</router-link>
        </div>
      <div class="left-div left-time plain-timeline" v-if="false">
        <ul id="line">
          <li>
            <div class="focus"></div>
            <div>敬请期待</div>
            <div>2026.3</div>
          </li>
          <li>
            <div class="focus"></div>
            <div>进军人工智能通识教育</div>
            <div>2026.2</div>
          </li>
          <li>
            <div class="focus"></div>
            <div>服务器部署</div>
            <div>2026.1</div>
          </li>
          <li>
            <div class="focus"></div>
            <div>Langchain版本V2.0</div>
            <div>2025.12</div>
          </li>
          <li>
            <div class="focus"></div>
            <div>Langchain版本V1.0</div>
            <div>2025.11</div>
          </li>
          <li>
            <div class="focus"></div>
            <div>进行全面升级</div>
            <div>2025.9</div>
          </li>
          <li>
            <div class="focus"></div>
            <div>完成初版</div>
            <div>2025.8</div>
          </li>
          <li>
            <div class="focus"></div>
            <div>项目启动</div>
            <div>2025.7</div>
          </li>
        </ul>
      </div>
    </div>
    <div class="zyyo-right">
      <header>
        <button class="logout-btn" @click="handleLogout" title="退出登录">
          <svg viewBox="0 0 1024 1024" width="16" height="16">
            <circle cx="512" cy="512" r="450" fill="currentColor"/>
          </svg>
          退出
        </button>
        <div class="index-logo" :style="{ backgroundImage: `url(${touxiangImg})` }"></div>
        <div class="welcome">
          <span class="welcome-line">Hello I' m</span>
          <span class="gradientText welcome-title">智青春教师辅助系统</span>
        </div>
        <div class="description">
          📝 <span class="purpleText">智青春教师辅助系统</span> 是一款为教师提供 
          <span class="purpleText textBackground">智能批改</span> 
          <span class="purpleText textBackground">成绩分析</span>  
          <span class="purpleText textBackground">智能组卷</span> 
          <span class="purpleText textBackground">代码分析</span>
          功能提高教学效率的教师辅助工具。
        </div>
        <div class="iconContainer">
          <a class="iconItem" href="https://qm.qq.com/q/iJCJ0Frfe8" target="_blank">
            <svg t="1704870588438" class="icon" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg" p-id="3174" >
              <path d="M926.47619 355.644952V780.190476a73.142857 73.142857 0 0 1-73.142857 73.142857H170.666667a73.142857 73.142857 0 0 1-73.142857-73.142857V355.644952l304.103619 257.828572a170.666667 170.666667 0 0 0 220.745142 0L926.47619 355.644952zM853.333333 170.666667a74.044952 74.044952 0 0 1 26.087619 4.778666 72.704 72.704 0 0 1 30.622477 22.186667 73.508571 73.508571 0 0 1 10.678857 17.67619c3.169524 7.509333 5.12 15.652571 5.607619 24.210286L926.47619 243.809524v24.380952L559.469714 581.241905a73.142857 73.142857 0 0 1-91.306666 2.901333l-3.632762-2.925714L97.52381 268.190476v-24.380952a72.899048 72.899048 0 0 1 40.155428-65.292191A72.97219 72.97219 0 0 1 170.666667 170.666667h682.666666z"  p-id="3175"></path>
            </svg>
            <div class="iconTip">Mail</div>
          </a>
          <a class="switch" href="javascript:void(0)">
                    <div class="onoffswitch">
            <input type="checkbox" name="onoffswitch" class="onoffswitch-checkbox" id="myonoffswitch" @click="toggleMode">
            <label class="onoffswitch-label" for="myonoffswitch">
                <span class="onoffswitch-inner"></span>
                <span class="onoffswitch-switch"></span>
            </label>
        </div>
          </a>
        </div>
        <div class="tanChiShe">
          <img id="tanChiShe" :src="snakeLightSvg" alt="">
        </div>
      </header>
      <main>
        <div class="title">
          <svg t="1705257422086" class="icon" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg" p-id="1891">
            <path d="M629.333333 202.666667v213.333333h277.333334v448h-512v-213.333333h-277.333334v-448h512z m213.333334 277.333333h-213.333334v170.666667h-170.666666v149.333333h384v-320z m-277.333334-213.333333h-384v320h213.333334v-170.666667h170.666666v-149.333333z m0 213.333333h-106.666666v106.666667h106.666666v-106.666667z"  p-id="1892"></path>
          </svg>
          智慧课堂 
        </div>
        <div class="projectList">
          <!-- AI通识教育入口 - 点击跳转到OpenMAIC智能课堂服务 -->
          <a 
            class="projectItem ai-course-item" 
            @click.prevent="navigateToOpenMAIC"
            href="javascript:void(0)"
          >
            <img :src="logoOpenmaicImg" alt="OpenMAIC" class="ai-course-logo">
          </a>
        </div>
        <div class="title">
          <svg t="1705257422086" class="icon" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg" p-id="1891">
            <path d="M629.333333 202.666667v213.333333h277.333334v448h-512v-213.333333h-277.333334v-448h512z m213.333334 277.333333h-213.333334v170.666667h-170.666666v149.333333h384v-320z m-277.333334-213.333333h-384v320h213.333334v-170.666667h170.666666v-149.333333z m0 213.333333h-106.666666v106.666667h106.666666v-106.666667z"  p-id="1892"></path>
          </svg>
          基础功能 
        </div>
        <div class="projectList" v-if="canAccessStudentFeatures">
          <!-- 智能批改项目 - 使用Vue Router跳转 -->
          <router-link v-if="canAccessAllFeatures" class="projectItem a" to="/intelligent-correction">
            <div class="projectItemLeft">
              <h1>智能批改</h1>
              <p>一键批改学生试题并给出分析结果</p>
            </div>
            <div class="projectItemRight">
              <img :src="i1Img" alt="">
            </div>
          </router-link>
          <!-- 成绩分析项目 - 使用Vue Router跳转 -->
          <router-link v-if="canAccessAllFeatures" class="projectItem b" to="/score-analysis">
            <div class="projectItemLeft">
              <h1>成绩分析</h1>
              <p>分析学生成绩，给出建议及发展规划</p>
            </div>
            <div class="projectItemRight">
              <img :src="i2Img" alt="">
            </div>
          </router-link>
          <!-- 智能组卷项目 - 使用Vue Router跳转 -->
          <router-link class="projectItem a" to="/intelligent-quiz">
            <div class="projectItemLeft">
              <h1>智能组卷</h1>
              <p>根据用户需求，自动组卷</p>
            </div>
            <div class="projectItemRight">
              <img :src="i3Img" alt="">
            </div>
          </router-link>
          <!-- 代码批改项目 - 使用Vue Router跳转 -->
          <router-link class="projectItem b" to="/code-review">
            <div class="projectItemLeft">
              <h1>代码批改</h1>
              <p>评测学生代码，进行打分</p>
            </div>
            <div class="projectItemRight">
              <img :src="i4Img" alt="">
            </div>
          </router-link>
          <!-- 提示词竞技场项目 - 使用Vue Router跳转 -->
          <router-link class="projectItem a" to="/prompt-arena">
            <div class="projectItemLeft">
              <h1>提示词竞技场</h1>
              <p>训练提示词编写能力，提升AI交互效果</p>
            </div>
            <div class="projectItemRight">
              <img :src="i5Img" alt="">
            </div>
          </router-link>
          <!-- 数字人学助项目 - 使用Vue Router跳转 -->
          <router-link class="projectItem b" to="/digital-study-assistant" @click="activateDigitalAssistant">
            <div class="projectItemLeft">
              <h1>数字人学助</h1>
              <p>提问时读取当前屏幕并实时互动讲解</p>
            </div>
            <div class="projectItemRight">
              <img :src="digitalAssistantImg" alt="">
            </div>
          </router-link>
        </div>
      </main>
    </div>
  </div>
</template>

<script>
import { useRouter } from 'vue-router'
import { useUserStore } from '../store/user'
import touxiangImg from '../../static/img/logo.jpg'
import snakeLightSvg from '../../static/svg/snake-Light.svg'
import snakeDarkSvg from '../../static/svg/snake-Dark.svg'
import logoOpenmaicImg from '../../static/img/logo-openmaic.png'
import i1Img from '../../static/img/i1.png'
import i2Img from '../../static/img/i2.png'
import i3Img from '../../static/img/i3.png'
import i4Img from '../../static/img/i4.png'
import i5Img from '../../static/img/i5.png'
import digitalAssistantImg from '../../static/img/女生形象标签头像设计.png'

export default {
  name: 'Index',
  computed: {
    userStore() {
      return useUserStore()
    },
    userRole() {
      return this.userStore.user?.role || 'teacher'
    },
    canAccessAllFeatures() {
      return this.userRole === 'teacher' || this.userRole === 'admin'
    },
    canAccessStudentFeatures() {
      return ['teacher', 'admin', 'student'].includes(this.userRole)
    }
  },
  data() {
    return {
      touxiangImg,
      snakeLightSvg,
      snakeDarkSvg,
      logoOpenmaicImg,
      i1Img,
      i2Img,
      i3Img,
      i4Img,
      i5Img,
      digitalAssistantImg
    }
  },
  methods: {
    toggleMode() {
      const html = document.documentElement;
      const tanChiSheImg = document.getElementById('tanChiShe');
      if (html.getAttribute('data-theme') === 'Dark') {
        html.removeAttribute('data-theme');
        html.classList.remove('Dark');
        if (tanChiSheImg) {
          tanChiSheImg.src = this.snakeLightSvg;
        }
      } else {
        html.setAttribute('data-theme', 'Dark');
        html.classList.add('Dark');
        if (tanChiSheImg) {
          tanChiSheImg.src = this.snakeDarkSvg;
        }
      }
    },
    handleLogout() {
      if (confirm('确定要退出登录吗？')) {
        const userStore = useUserStore()
        userStore.logout()
        localStorage.removeItem('digitalAssistantEnabled')
        this.$router.push('/login')
      }
    },
    navigateToOpenMAIC() {
      window.location.href = '/openmaic/'
    },
    activateDigitalAssistant() {
      localStorage.setItem('digitalAssistantEnabled', 'true')
    }
  },
  mounted() {
    // 页面加载完成后执行的初始化操作
    // 可以在这里添加原script.js中的一些功能
  }
}
</script>

<style scoped>
/* 页面特定的样式可以在这里添加 */

.welcome {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 8px;
}

.welcome-line {
  display: block;
}

.welcome-title {
  display: block;
  line-height: 1.1;
}

.plain-timeline {
  background: transparent !important;
  box-shadow: none !important;
  border: none !important;
  padding: 0 !important;
  border-radius: 0 !important;
}

.plain-timeline :deep(#line) {
  background: transparent !important;
  box-shadow: none !important;
  border: none !important;
  padding: 0 !important;
}

.plain-timeline :deep(li) {
  background: transparent !important;
}

/* 确保 header 能够作为定位基准 */
header {
  position: relative;
}

/* 退出登录按钮样式 - 红色调 */
.logout-btn {
  position: absolute;
  top: 20px;
  right: 20px;
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  background-color: rgba(255, 255, 255, 0.9);
  color: #dc3545; /* 红色主题 */
  border: 1px solid #dc3545;
  border-radius: 20px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 600;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  z-index: 10;
}

.logout-btn svg {
  fill: currentColor;
  margin-top: -2px;
}

.logout-btn:hover {
  background-color: #dc3545;
  color: white;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(220, 53, 69, 0.3);
}

.logout-btn:active {
  transform: translateY(0);
}

/* AI Literacy 大图标样式 - 与智青春教师辅助系统标题风格一致 */
.ai-course-item {
  width: calc(100% - 15px) !important;
  display: flex !important;
  justify-content: center !important;
  align-items: center !important;
  text-decoration: none !important;
  height: 120px !important;
  border-radius: 12px !important;
  background: linear-gradient(135deg, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0.05) 100%) !important;
  border: 1px solid rgba(255,255,255,0.1) !important;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1) !important;
  transition: all 0.4s ease !important;
  position: relative;
  overflow: hidden;
}

.ai-course-item::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255,255,255,0.1), transparent);
  transition: left 0.5s ease;
}

.ai-course-item:hover::before {
  left: 100%;
}

.ai-course-item:hover {
  transform: translateY(-3px) !important;
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.15) !important;
  border-color: rgba(255,255,255,0.2) !important;
}

.ai-course-logo {
  max-width: 80%;
  max-height: 70px;
  object-fit: contain;
  transition: transform 0.4s ease;
}

.ai-course-item:hover .ai-course-logo {
  transform: scale(1.05);
}

/* 响应式适配 */
@media (max-width: 768px) {
  .ai-course-content {
    font-size: 32px;
    letter-spacing: 1px;
  }
  
  .ai-course-item {
    height: 100px !important;
  }
}

@media (max-width: 480px) {
  .ai-course-content {
    font-size: 24px;
    letter-spacing: 0.5px;
  }
  
  .ai-course-item {
    height: 80px !important;
  }
}
</style>
