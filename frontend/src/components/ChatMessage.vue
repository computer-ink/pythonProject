<script setup lang="ts">
import type { Message } from '../types/chat'

defineProps<{ message: Message }>()
</script>

<template>
  <div :class="['message-row', message.role]">
    <div class="avatar">
      <div v-if="message.role === 'assistant'" class="avatar-inner ai">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M12 2a4 4 0 0 1 4 4v1h2a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2h2V6a4 4 0 0 1 4-4z"/>
          <circle cx="12" cy="14" r="2"/>
          <path d="M10 19h4"/>
        </svg>
      </div>
      <div v-else class="avatar-inner user">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <circle cx="12" cy="8" r="4"/>
          <path d="M6 21v-2a4 4 0 0 1 4-4h4a4 4 0 0 1 4 4v2"/>
        </svg>
      </div>
    </div>
    <div class="message-body">
      <div class="message-role">{{ message.role === 'assistant' ? 'AI' : 'You' }}</div>
      <div class="message-content">{{ message.content }}</div>
      <div class="message-time">{{ new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) }}</div>
    </div>
  </div>
</template>

<style scoped>
.message-row {
  display: flex;
  gap: 14px;
  padding: 18px 24px;
  animation: slideIn 0.35s ease-out;
}

.message-row.user {
  flex-direction: row-reverse;
}

.avatar {
  flex-shrink: 0;
  width: 36px;
  height: 36px;
}

.avatar-inner {
  width: 100%;
  height: 100%;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.avatar-inner.ai {
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
}

.avatar-inner.user {
  background: linear-gradient(135deg, #10b981, #059669);
}

.message-body {
  max-width: 72%;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.user .message-body {
  align-items: flex-end;
}

.message-role {
  font-size: 12px;
  font-weight: 600;
  color: #9ca3af;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.message-content {
  font-size: 15px;
  line-height: 1.65;
  color: #1f2937;
  background: #f3f4f6;
  padding: 12px 18px;
  border-radius: 16px;
  border-top-left-radius: 4px;
  word-break: break-word;
  white-space: pre-wrap;
}

.user .message-content {
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  color: #fff;
  border-radius: 16px;
  border-top-right-radius: 4px;
}

.message-time {
  font-size: 11px;
  color: #d1d5db;
  padding: 0 4px;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateY(12px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
