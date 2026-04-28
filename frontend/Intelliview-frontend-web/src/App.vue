<template>
  <div class="app-shell">
    <router-view v-slot="{ Component }">
      <transition name="fade" mode="out-in">
        <component :is="Component" />
      </transition>
    </router-view>
  </div>
</template>

<script setup lang="ts">
// Root app shell
</script>

<style>
:root {
  color-scheme: light;
  --color-primary: #2f6fed;
  --color-primary-strong: #1f53b8;
  --color-primary-soft: rgba(47, 111, 237, 0.1);
  --color-accent: #18a999;
  --color-accent-soft: rgba(24, 169, 153, 0.12);
  --color-warm: #d9822b;
  --color-warm-soft: rgba(240, 138, 36, 0.14);
  --color-success: #19a97b;
  --color-danger: #d64545;
  --color-bg: #f4f7fb;
  --color-bg-elevated: rgba(255, 255, 255, 0.92);
  --color-bg-panel: #ffffff;
  --color-bg-muted: #ebf1ff;
  --color-bg-strong: #dfe9ff;
  --color-border: rgba(138, 155, 188, 0.24);
  --color-border-strong: rgba(68, 92, 134, 0.26);
  --color-text: #18233a;
  --color-text-secondary: #4c5d7a;
  --color-text-muted: #7d8ca7;
  --shadow-card: 0 14px 34px rgba(29, 45, 82, 0.07);
  --shadow-soft: 0 8px 20px rgba(47, 111, 237, 0.1);
  --shadow-strong: 0 18px 36px rgba(31, 83, 184, 0.16);
  --radius-xl: 8px;
  --radius-lg: 8px;
  --radius-md: 8px;
  --radius-sm: 6px;
}

html {
  scroll-behavior: smooth;
}

html.dark-mode {
  color-scheme: dark;
  --color-primary: #7da2ff;
  --color-primary-strong: #a8c0ff;
  --color-primary-soft: rgba(125, 162, 255, 0.18);
  --color-accent: #52d4c7;
  --color-accent-soft: rgba(82, 212, 199, 0.16);
  --color-warm: #ffb45b;
  --color-warm-soft: rgba(255, 180, 91, 0.14);
  --color-success: #57d89f;
  --color-danger: #ff7b7b;
  --color-bg: #0f1728;
  --color-bg-elevated: rgba(17, 27, 46, 0.88);
  --color-bg-panel: #16233b;
  --color-bg-muted: #1d2e4d;
  --color-bg-strong: #21365a;
  --color-border: rgba(136, 164, 215, 0.18);
  --color-border-strong: rgba(168, 191, 235, 0.26);
  --color-text: #f2f6ff;
  --color-text-secondary: #c0cbe0;
  --color-text-muted: #8ea0c3;
  --shadow-card: 0 24px 56px rgba(0, 0, 0, 0.24);
  --shadow-soft: 0 12px 28px rgba(0, 0, 0, 0.2);
  --shadow-strong: 0 24px 48px rgba(0, 0, 0, 0.3);
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: "Avenir Next", "PingFang SC", "Microsoft YaHei", "Helvetica Neue", sans-serif;
  background: var(--color-bg);
  color: var(--color-text);
  transition: background 0.28s ease, color 0.28s ease;
}

a {
  color: inherit;
}

button,
input,
select,
textarea {
  font: inherit;
}

#app,
.app-shell {
  min-height: 100vh;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.24s ease, transform 0.24s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: translateY(8px);
}

/* User pages compact display layer: smaller presentation type, more visible modules. */
:where(
  .home-page,
  .favorites-page,
  .profile-page,
  .history-page,
  .practice-page,
  .bank-page,
  .studio-page,
  .rank-page,
  .question-detail-container,
  .interview-create-page,
  .loading-page
) :where(.hero-copy h1, .profile-identity h1, .page-brief h1, .hero-title, .question-title) {
  font-size: clamp(30px, 5vw, 58px) !important;
  line-height: 1.06 !important;
}

:where(
  .home-page,
  .favorites-page,
  .profile-page,
  .history-page,
  .practice-page,
  .bank-page,
  .studio-page,
  .rank-page,
  .question-detail-container,
  .interview-create-page
) :where(.section-heading h2, .visual-copy h2, .panel-title h2, .info-panel h2, .training-panel h2, .resume-panel h2, .review-title h2) {
  font-size: clamp(22px, 2.8vw, 34px) !important;
  line-height: 1.15 !important;
}

:where(
  .home-page,
  .favorites-page,
  .profile-page,
  .history-page,
  .practice-page,
  .bank-page,
  .studio-page,
  .rank-page,
  .question-detail-container,
  .interview-create-page
) :where(.hero-desc, .hero-copy p, .section-heading p, .visual-copy p, .page-brief p, .profile-identity p, .panel-title p) {
  font-size: 14px !important;
  line-height: 1.68 !important;
}

.home-page :where(.hero-section, .path-section, .resource-section),
.favorites-page :where(.favorites-hero, .favorites-content),
.profile-page :where(.profile-hero, .profile-grid),
.history-page :where(.history-hero, .history-content),
.studio-page :where(.page-brief, .studio-grid),
.bank-page :where(.bank-hero, .bank-content),
.rank-page :where(.rank-hero, .ranking-shell),
.interview-create-page :where(.create-hero, .create-content) {
  padding-top: clamp(24px, 4vw, 44px) !important;
}

.home-page .hero-section {
  padding-bottom: 28px !important;
}

.home-page .hero-grid {
  gap: clamp(22px, 4vw, 48px) !important;
  align-items: start !important;
}

.home-page .hero-copy h1 {
  margin-top: 14px !important;
}

.home-page .hero-desc,
.home-page .hero-actions,
.home-page .stats {
  margin-top: 18px !important;
}

.home-page .stats article {
  padding-top: 12px !important;
  padding-bottom: 12px !important;
}

.home-page .stats strong {
  font-size: 24px !important;
}

.home-page .interview-orb {
  min-height: 390px !important;
  padding: 22px !important;
  gap: 18px !important;
}

.home-page .orb-trigger {
  width: min(220px, 54vw) !important;
}

.home-page .orb-core {
  font-size: 30px !important;
}

.home-page .orb-copy strong {
  font-size: clamp(20px, 2.2vw, 28px) !important;
}

.home-page .orb-copy p {
  font-size: 13px !important;
  line-height: 1.6 !important;
}

.home-page .path-section {
  padding-bottom: 24px !important;
}

.home-page .path-grid {
  margin-top: 16px !important;
}

.home-page .path-card {
  min-height: 136px !important;
  padding: 18px !important;
  gap: 9px !important;
}

.home-page .path-icon,
.home-page .role-icon {
  width: 38px !important;
  height: 38px !important;
  font-size: 18px !important;
}

.home-page .path-card strong,
.home-page .role-card h3 {
  font-size: 16px !important;
}

.home-page .path-card p,
.home-page .role-card p,
.home-page .question-card p {
  font-size: 12px !important;
  line-height: 1.55 !important;
}

.home-page .resource-inner {
  gap: 32px !important;
}

.home-page .visual-section {
  padding: 22px !important;
}

.home-page .interview-record-card,
.home-page .interview-empty-card {
  margin-top: 18px !important;
  padding: 16px !important;
}

.home-page .question-grid,
.home-page .role-grid {
  margin-top: 16px !important;
  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)) !important;
  gap: 12px !important;
}

.home-page .question-card {
  min-height: 128px !important;
  padding: 16px !important;
  gap: 8px !important;
}

.home-page .question-card h3 {
  font-size: 14px !important;
  line-height: 1.45 !important;
}

.home-page .role-card {
  min-height: 168px !important;
  padding: 16px !important;
  gap: 9px !important;
}

@media (max-width: 680px) {
  :where(
    .home-page,
    .favorites-page,
    .profile-page,
    .history-page,
    .practice-page,
    .bank-page,
    .studio-page,
    .rank-page,
    .question-detail-container,
    .interview-create-page
  ) :where(.hero-copy h1, .profile-identity h1, .page-brief h1, .hero-title, .question-title) {
    font-size: clamp(28px, 10vw, 40px) !important;
  }
}

/* Stronger density pass: remove page-level blank bands and fixed hero bulk. */
:where(
  .create-main,
  .favorites-main,
  .history-main,
  .profile-main,
  .studio-main,
  .bank-main,
  .rank-main,
  .detail-main
) {
  padding-top: 14px !important;
  padding-bottom: 46px !important;
}

:where(.create-hero, .favorites-hero, .history-hero, .profile-hero, .question-hero) {
  align-items: start !important;
  gap: clamp(18px, 3vw, 38px) !important;
  margin-top: 0 !important;
}

:where(.hero-copy, .profile-identity, .page-brief) {
  align-content: start !important;
  gap: 10px !important;
  padding-top: 0 !important;
}

:where(.hero-copy h1, .profile-identity h1, .page-brief h1) {
  margin-top: 8px !important;
  max-width: 720px !important;
}

:where(.hero-copy p, .profile-identity p, .page-brief p) {
  max-width: 680px !important;
}

.interview-create-page .create-main {
  padding-top: 10px !important;
}

.interview-create-page .create-hero {
  grid-template-columns: minmax(0, 1.1fr) minmax(300px, 0.62fr) !important;
}

.interview-create-page .interview-orb {
  min-height: 292px !important;
  padding: 18px !important;
  gap: 12px !important;
  align-content: center !important;
}

.interview-create-page .orb-trigger {
  width: min(168px, 40vw) !important;
}

.interview-create-page .orb-copy {
  gap: 5px !important;
}

.interview-create-page .orb-copy strong {
  font-size: 22px !important;
}

.interview-create-page .orb-copy p {
  font-size: 12px !important;
  line-height: 1.45 !important;
}

.interview-create-page .setup-layout {
  margin-top: 16px !important;
  grid-template-columns: minmax(250px, 0.32fr) minmax(0, 1fr) !important;
  gap: 14px !important;
}

.interview-create-page .readiness-panel,
.interview-create-page .setup-panel {
  padding: 16px !important;
}

.interview-create-page .setup-panel {
  gap: 14px !important;
}

.interview-create-page .panel-head {
  padding-bottom: 12px !important;
}

.interview-create-page .field-block {
  gap: 8px !important;
}

.interview-create-page .resume-section,
.interview-create-page .resume-preview {
  padding: 12px !important;
}

:where(.favorites-page, .history-page, .profile-page, .studio-page, .bank-page, .rank-page) :where(.stat-card, .hero-stat, .summary-card, .profile-card, .rank-card) {
  min-height: auto !important;
  padding: 14px !important;
}

:where(.favorites-page, .history-page, .profile-page, .studio-page, .bank-page, .rank-page) :where(.favorites-content, .review-shell, .profile-grid, .studio-layout, .bank-content, .ranking-shell) {
  margin-top: 16px !important;
}

.profile-page .profile-grid {
  margin-top: 18px !important;
}

.profile-page .resume-panel {
  min-height: 420px !important;
}

.home-page .hero-section {
  padding-top: 16px !important;
}

.home-page .interview-orb {
  min-height: 320px !important;
}

.home-page .resource-section {
  padding-top: 12px !important;
}

@media (max-width: 1180px) {
  .interview-create-page .create-hero,
  :where(.favorites-hero, .history-hero, .profile-hero) {
    grid-template-columns: 1fr !important;
  }
}

@media (max-width: 680px) {
  :where(
    .create-main,
    .favorites-main,
    .history-main,
    .profile-main,
    .studio-main,
    .bank-main,
    .rank-main,
    .detail-main
  ) {
    padding-top: 10px !important;
  }

  .interview-create-page .interview-orb {
    min-height: 240px !important;
  }
}
</style>
