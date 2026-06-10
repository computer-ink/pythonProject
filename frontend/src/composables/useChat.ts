import { ref, nextTick } from 'vue'
import type { Message } from '../types/chat'


function generateId(): string {
  return Date.now().toString(36) + Math.random().toString(36).slice(2, 8)
}

export function useChat() {
  const messages = ref<Message[]>([])
  const isTyping = ref(false)

  function addMessage(role: 'user' | 'assistant', content: string) {
    messages.value.push({
      id: generateId(),
      role,
      content,
      timestamp: Date.now(),
    })
  }

  async function sendMessage(content: string) {
    addMessage('user', content)
    isTyping.value = true

    try {
      const res = await fetch('/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: content }),
      })
      const data = await res.json()
      addMessage('assistant', data.reply)
    } catch {
      addMessage('assistant', '抱歉，请求失败，请稍后再试。')
    } finally {
      isTyping.value = false
    }

    await nextTick()
  }

  function clearMessages() {
    messages.value = []
  }

  return { messages, isTyping, sendMessage, clearMessages }
}
