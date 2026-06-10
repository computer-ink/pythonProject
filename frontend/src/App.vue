<script setup lang="ts">
import { watch, ref, nextTick } from 'vue'
import { useChat } from './composables/useChat'
import ChatMessage from './components/ChatMessage.vue'
import ChatInput from './components/ChatInput.vue'

const { messages, isTyping, sendMessage, clearMessages } = useChat()
const chatBody = ref<HTMLElement | null>(null)

async function scrollToBottom() {
  await nextTick()
  if (chatBody.value) {
    chatBody.value.scrollTop = chatBody.value.scrollHeight
  }
}

watch(messages, scrollToBottom, { deep: true })
watch(isTyping, scrollToBottom)
</script>

<template>
  <div class="chat-app">
    <header class="chat-header">
      <div class="header-left">
        <div>
          <h1 class="header-title">数据分析助手</h1>
          <p class="header-status">{{ isTyping ? 'Typing...' : 'Online' }}</p>
        </div>
      </div>
      <button class="clear-btn" @click="clearMessages" v-if="messages.length">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <polyline points="3 6 5 6 21 6"/>
          <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>
        </svg>
        Clear
      </button>
    </header>

    <div ref="chatBody" class="chat-body">
      <div v-if="messages.length === 0" class="empty-state">
        <div class="empty-icon">
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
            <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
          </svg>
        </div>
        <h2>开始一个对话</h2>
        <p>发送一段话进行分析</p>
      </div>

      <ChatMessage v-for="msg in messages" :key="msg.id" :message="msg" />

      <div v-if="isTyping" class="typing-indicator">
        <div class="avatar-inner ai">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M12 2a4 4 0 0 1 4 4v1h2a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2h2V6a4 4 0 0 1 4-4z"/>
            <circle cx="12" cy="14" r="2"/>
            <path d="M10 19h4"/>
          </svg>
        </div>
        <div class="typing-dots">
          <span class="dot"></span>
          <span class="dot"></span>
          <span class="dot"></span>
        </div>
      </div>
    </div>

    <ChatInput @send="sendMessage" />
  </div>
</template>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  background: #fff;
}

#app {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  padding: 20px;
}
</style>

<style scoped>
.chat-app {
  width: 1000px;
  height: 92vh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.chat-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 24px;
  border-bottom: 1px solid #f3f4f6;
  flex-shrink: 0;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.header-title {
  font-size: 17px;
  font-weight: 600;
  color: #111827;
}

.header-status {
  font-size: 13px;
  color: #10b981;
  font-weight: 500;
}

.clear-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 14px;
  border: 1px solid #e5e7eb;
  border-radius: 10px;
  color: #6b7280;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
  font-family: inherit;
}

.clear-btn:hover {
  background: #fef2f2;
  border-color: #fecaca;
  color: #ef4444;
}

.chat-body {
  /* width: 800px; */
  flex: 1;
  overflow-y: auto;
  scroll-behavior: smooth;
}

.chat-body::-webkit-scrollbar {
  width: 6px;
}

.chat-body::-webkit-scrollbar-track {
  background: transparent;
}

.chat-body::-webkit-scrollbar-thumb {
  background: #e5e7eb;
  border-radius: 3px;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  gap: 12px;
  color: #d1d5db;
}

.empty-icon {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: #f9fafb;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #d1d5db;
  margin-bottom: 8px;
}

.empty-state h2 {
  font-size: 18px;
  font-weight: 600;
  color: #9ca3af;
}

.empty-state p {
  font-size: 14px;
  color: #d1d5db;
}

.typing-indicator {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 18px 24px;
}

.avatar-inner {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  flex-shrink: 0;
}

.avatar-inner.ai {
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
}

.typing-dots {
  display: flex;
  gap: 5px;
  padding: 14px 18px;
  background: #f3f4f6;
  border-radius: 16px;
  border-top-left-radius: 4px;
}

.dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #9ca3af;
  animation: bounce 1.4s infinite ease-in-out both;
}

.dot:nth-child(1) { animation-delay: -0.32s; }
.dot:nth-child(2) { animation-delay: -0.16s; }

@keyframes bounce {
  0%, 80%, 100% {
    transform: scale(0.6);
    opacity: 0.4;
  }
  40% {
    transform: scale(1);
    opacity: 1;
  }
}
</style>
