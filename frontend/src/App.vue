<template>
  <div class="flex h-screen bg-gradient-to-br from-[#FFE8E8] via-[#F5E6F0] to-[#D4DBF4]">
    <aside class="flex flex-col h-screen w-[300px] bg-gradient-to-br from-[#2B5AA8] via-[#3d6bb5] to-[#4A8FE7] p-8 justify-between shadow-[4px_0_24px_rgba(0,0,0,0.15)]">
      <div class="flex flex-col gap-4">
        <div class="mb-6">
          <div class="flex items-center gap-3 mb-6">
            <div class="bg-gradient-to-br from-white/30 to-white/10 rounded-xl size-12 flex items-center justify-center text-white backdrop-blur-sm shadow-lg">
              <span class="material-symbols-outlined text-2xl font-light">auto_stories</span>
            </div>
            <div class="flex flex-col">
              <h1 class="text-white text-lg font-bold tracking-tight drop-shadow-sm">Conversa com Docs</h1>
              <p class="text-white/70 text-xs font-medium">Squad IA - Soluções Digitais</p>
            </div>
          </div>
        </div>
        <div class="flex flex-col gap-2">
          <div v-for="nb in notebooks" :key="nb.id" :class="['rounded-xl p-2 mb-2 transition-all duration-300 group cursor-pointer flex items-center gap-3 border', currentNotebook === nb.id ? 'bg-white/95 backdrop-blur-sm shadow-[0_4px_12px_rgba(0,0,0,0.15)] border-white/50' : 'bg-white/5 backdrop-blur-sm hover:bg-white/10 border-white/10 hover:border-white/20']">
            <button @click="selectNotebook(nb.id)" class="flex items-center gap-3 flex-1 min-w-0">
              <div :class="['w-9 h-9 rounded-lg flex items-center justify-center shrink-0 transition-all duration-300', currentNotebook === nb.id ? 'bg-gradient-to-br from-[#2B5AA8] to-[#1E88E5] shadow-md' : 'bg-white/15']">
                <span :class="['material-symbols-outlined text-lg', currentNotebook === nb.id ? 'text-white' : 'text-white/80']">description</span>
              </div>
              <div class="flex-1 min-w-0 text-left">
                <p :class="['text-sm font-semibold truncate', currentNotebook === nb.id ? 'text-[#2B5AA8]' : 'text-white drop-shadow-sm']">{{ nb.name }}</p>
              </div>
            </button>
            <div class="relative shrink-0">
              <button @click="toggleNotebookMenu(nb.id)" :class="['p-1.5 rounded-lg transition-all', currentNotebook === nb.id ? 'hover:bg-[#2B5AA8]/10 opacity-0 group-hover:opacity-100' : 'hover:bg-white/15 opacity-0 group-hover:opacity-100']">
                <span :class="['material-symbols-outlined text-base', currentNotebook === nb.id ? 'text-[#2B5AA8]' : 'text-white/80']">more_vert</span>
              </button>
              <div v-if="notebookMenuOpen === nb.id" class="absolute right-0 mt-1 w-40 bg-white rounded-xl shadow-[0_4px_12px_rgba(0,0,0,0.1)] border-0 z-10">
                <button @click="startRenameNotebook(nb)" class="w-full px-4 py-2 text-left text-sm hover:bg-[rgba(43,93,168,0.08)] text-[#2C2C2C] rounded-t-xl transition-colors">Renomear</button>
                <button @click="confirmDeleteNotebook(nb.id)" class="w-full px-4 py-2 text-left text-sm hover:bg-[rgba(43,93,168,0.08)] text-[#FF6B35] rounded-b-xl transition-colors">Deletar</button>
              </div>
            </div>
          </div>
        </div>
      </div>
      <button @click="showNewNotebookModal = true" class="flex w-full items-center justify-center rounded-xl h-12 px-5 bg-gradient-to-r from-white to-white/95 hover:from-white hover:to-white text-[#2B5AA8] text-sm font-bold gap-2 shadow-[0_4px_16px_rgba(0,0,0,0.2)] transition-all duration-300 hover:shadow-[0_6px_20px_rgba(0,0,0,0.25)] hover:scale-[1.02]">
        <span class="material-symbols-outlined text-xl">add_circle</span>
        <span class="tracking-wide">Novo Notebook</span>
      </button>
    </aside>

    <main v-if="!currentNotebook" class="flex-1 flex items-center justify-center bg-background-light dark:bg-background-dark">
      <div class="text-center">
        <span class="material-symbols-outlined text-6xl text-slate-400 mb-4">description</span>
        <h3 class="text-xl font-bold text-[#0e141b] dark:text-slate-50">Nenhum notebook selecionado</h3>
        <p class="text-slate-500 dark:text-slate-400 mt-2">Crie ou selecione um notebook para começar</p>
      </div>
    </main>

    <main v-else class="flex-1 flex">
      <aside class="w-80 bg-white/70 backdrop-blur-[10px] border-r border-white/30 flex flex-col">
        <div class="p-6 border-b border-white/30 flex items-center justify-between">
          <h2 class="text-xl font-bold text-[#2B5AA8]">FONTES</h2>
          <button @click="showUploadModal = true" class="w-10 h-10 rounded-full hover:bg-[rgba(0,0,0,0.05)] flex items-center justify-center transition-colors">
            <span class="material-symbols-outlined text-[#2B5AA8]">add</span>
          </button>
        </div>
        
        <div class="flex-1 overflow-y-auto p-4">
          <div v-if="sources.length === 0" class="text-center py-8">
            <span class="material-symbols-outlined text-4xl text-slate-400 mb-2">upload_file</span>
            <p class="text-sm text-slate-500 dark:text-slate-400">Nenhuma fonte ainda</p>
            <button @click="showUploadModal = true" class="mt-3 text-sm text-primary hover:underline">Adicionar fonte</button>
          </div>
          
          <div v-else class="space-y-2">
            <div v-for="source in sources" :key="source.id" class="flex items-start gap-3 p-4 rounded-xl bg-white shadow-[0_2px_8px_rgba(0,0,0,0.06)] hover:shadow-[0_4px_12px_rgba(0,0,0,0.1)] hover:-translate-y-0.5 transition-all duration-300 mb-3">
              <input type="checkbox" v-model="source.enabled" class="mt-1 rounded border-[#E0E0E0] text-[#2B5AA8] focus:ring-[#2B5AA8]"/>
              <div class="flex-1 min-w-0">
                <div class="flex items-center gap-2">
                  <span class="material-symbols-outlined text-sm" :class="getFileIcon(source.name).color">{{ getFileIcon(source.name).icon }}</span>
                  <p class="text-sm font-medium text-[#0e141b] dark:text-slate-50 truncate">{{ source.name }}</p>
                  <button v-if="canViewSource(source)" @click="viewSource(source)" class="ml-auto p-1 rounded hover:bg-slate-100 text-primary">
                    <span class="material-symbols-outlined text-sm">open_in_new</span>
                  </button>
                </div>
                <p class="text-xs text-slate-500 dark:text-slate-400 mt-1">{{ source.type }}</p>
              </div>
            </div>
          </div>
        </div>
      </aside>

      <div class="flex-1 flex">
        <div class="flex-1 flex flex-col bg-background-light dark:bg-background-dark">
          <div class="border-b border-slate-200 dark:border-slate-800 bg-white dark:bg-background-dark">
            <div class="flex items-center justify-between px-4 pt-4">
              <div class="flex gap-4">
                <button @click="currentTab = 'summary'" :class="['pb-3 px-2 text-sm font-medium border-b-2 transition-colors', currentTab === 'summary' ? 'border-primary text-primary' : 'border-transparent text-slate-500 hover:text-slate-700 dark:text-slate-400 dark:hover:text-slate-300']">Resumo</button>
                <button @click="currentTab = 'chat'" :class="['pb-3 px-2 text-sm font-medium border-b-2 transition-colors', currentTab === 'chat' ? 'border-primary text-primary' : 'border-transparent text-slate-500 hover:text-slate-700 dark:text-slate-400 dark:hover:text-slate-300']">Chat</button>
              </div>
              <button v-if="currentTab === 'chat'" @click="showConversationsSidebar = !showConversationsSidebar" class="rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800">
                <span class="material-symbols-outlined text-primary">{{ showConversationsSidebar ? 'close' : 'history' }}</span>
              </button>
            </div>
          </div>

        <div v-if="currentTab === 'summary'" class="flex-1 p-6 overflow-y-auto">
          <div class="max-w-4xl mx-auto">
            <div class="bg-white dark:bg-slate-900/70 rounded-xl p-8 border border-slate-200 dark:border-slate-800">
              <div class="flex items-center justify-between mb-6">
                <h2 class="text-2xl font-bold text-[#0e141b] dark:text-slate-50">Resumo das Fontes</h2>
                <button @click="generateSummary" :disabled="summaryLoading" :class="['px-4 py-2 text-white rounded-lg text-sm font-bold disabled:opacity-50 transition-all', summaryButtonHighlighted ? 'bg-orange-500 hover:bg-orange-600 animate-pulse' : 'bg-primary hover:bg-primary/90']">
                  {{ summaryLoading ? 'Gerando...' : 'Atualizar Resumo' }}
                </button>
              </div>
              
              <div v-if="summaryLoading" class="flex items-center justify-center py-12">
                <div class="flex space-x-2">
                  <div class="w-3 h-3 bg-primary rounded-full animate-bounce"></div>
                  <div class="w-3 h-3 bg-primary rounded-full animate-bounce" style="animation-delay: 0.1s"></div>
                  <div class="w-3 h-3 bg-primary rounded-full animate-bounce" style="animation-delay: 0.2s"></div>
                </div>
              </div>
              
              <div v-else-if="summary" class="prose prose-sm dark:prose-invert max-w-none" v-html="renderMarkdown(summary)"></div>
              
              <div v-else class="text-center py-12">
                <span class="material-symbols-outlined text-6xl text-slate-400 mb-4">summarize</span>
                <p class="text-slate-500 dark:text-slate-400">Adicione fontes para gerar um resumo automático</p>
              </div>
            </div>
          </div>
        </div>

        <div v-else-if="currentTab === 'chat'" class="flex-1 p-6 overflow-y-auto" ref="chatContainer">
          <div v-if="messages.length === 0" class="flex items-center justify-center h-full">
            <div class="bg-white dark:bg-slate-900/70 rounded-xl p-8 text-center border border-slate-200 dark:border-slate-800">
              <span class="material-symbols-outlined text-primary text-5xl mb-4">chat</span>
              <h3 class="text-xl font-bold text-[#0e141b] dark:text-slate-100">Bem-vindo ao Chat!</h3>
              <p class="text-slate-500 dark:text-slate-400 mt-2">Inicie uma conversa com a IA para obter insights das suas fontes.</p>
            </div>
          </div>

          <div v-else class="max-w-4xl mx-auto space-y-4">
            <div v-for="(msg, idx) in messages" :key="idx" class="flex items-start gap-3 mb-3" :class="msg.type === 'user' ? 'justify-end' : ''">
              <div v-if="msg.type !== 'user'" class="bg-[#2B5AA8] rounded-full size-10 flex items-center justify-center text-white text-sm font-bold shrink-0">AI</div>
              <div :class="['p-5 shadow-[0_2px_8px_rgba(0,0,0,0.08)]', msg.type === 'user' ? 'bg-[#2B7DE9] text-white rounded-[18px_18px_4px_18px] max-w-[70%]' : 'bg-white text-[#2C2C2C] rounded-[18px_18px_18px_4px] max-w-[80%]']">
                <div v-if="msg.type === 'user'" class="text-sm leading-relaxed">{{ msg.content }}</div>
                <div v-else class="text-sm prose prose-sm max-w-none leading-relaxed" v-html="renderMarkdown(msg.content)"></div>
                <div v-if="msg.sources && msg.sources.length" class="mt-3 text-xs opacity-75 pt-2 border-t border-current/10">Fontes: {{ msg.sources.join(', ') }}</div>
              </div>
              <div v-if="msg.type === 'user'" class="bg-[#4A8FE7] rounded-full size-10 flex items-center justify-center text-white text-sm font-bold shrink-0">U</div>
            </div>

            <div v-if="sending" class="flex items-start gap-3">
              <div class="bg-primary rounded-full size-8 flex items-center justify-center text-white text-xs font-bold">AI</div>
              <div class="bg-white dark:bg-slate-900/70 p-4 rounded-lg rounded-bl-none">
                <div class="flex space-x-2">
                  <div class="w-2 h-2 bg-primary rounded-full animate-bounce"></div>
                  <div class="w-2 h-2 bg-primary rounded-full animate-bounce" style="animation-delay: 0.1s"></div>
                  <div class="w-2 h-2 bg-primary rounded-full animate-bounce" style="animation-delay: 0.2s"></div>
                </div>
              </div>
            </div>
          </div>
        </div>

          <div v-if="currentTab === 'chat'" class="p-6 border-t border-white/30 bg-white/70 backdrop-blur-[10px]">
            <div class="max-w-4xl mx-auto flex items-center gap-3">
              <input v-model="userMessage" @keyup.enter="sendMessage" :disabled="sending" class="flex-1 px-5 py-3 border border-[#E0E0E0] rounded-[24px] bg-white text-[#2C2C2C] text-sm shadow-[0_2px_6px_rgba(0,0,0,0.05)] focus:outline-none focus:border-[#2B7DE9] focus:shadow-[0_2px_8px_rgba(43,125,233,0.15)] transition-all" placeholder="Faça uma pergunta..."/>
              <button @click="sendMessage" :disabled="!userMessage.trim() || sending" class="w-12 h-12 bg-[#2B5AA8] hover:bg-[#1E4A8F] text-white rounded-full disabled:opacity-50 flex items-center justify-center shadow-[0_2px_8px_rgba(0,0,0,0.08)] transition-all duration-200 hover:-translate-y-0.5">
                <span class="material-symbols-outlined">send</span>
              </button>
            </div>
          </div>
        </div>

        <aside v-if="showConversationsSidebar" class="w-80 bg-white dark:bg-background-dark border-l border-slate-200 dark:border-slate-800 flex flex-col">
          <div class="p-4 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between">
            <h2 class="text-lg font-bold text-[#0e141b] dark:text-slate-50">Conversas</h2>
            <button @click="createNewConversation" class="p-2 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800">
              <span class="material-symbols-outlined text-primary">add</span>
            </button>
          </div>
          <div class="flex-1 overflow-y-auto p-4">
            <div class="space-y-2">
              <div v-for="conv in conversations" :key="conv.id" @click="selectConversation(conv.id)" :class="['p-3 rounded-lg cursor-pointer group', currentConversation === conv.id ? 'bg-primary/10 dark:bg-primary/20' : 'hover:bg-slate-50 dark:hover:bg-slate-800']">
                <div class="flex items-center justify-between">
                  <p :class="['text-sm font-medium truncate', currentConversation === conv.id ? 'text-primary' : 'text-[#0e141b] dark:text-slate-50']">{{ conv.title }}</p>
                  <button v-if="conversations.length > 1" @click.stop="deleteConversation(conv.id)" class="opacity-0 group-hover:opacity-100 p-1 rounded hover:bg-slate-200 dark:hover:bg-slate-700">
                    <span class="material-symbols-outlined text-sm text-red-500">delete</span>
                  </button>
                </div>
                <p class="text-xs text-slate-500 dark:text-slate-400 mt-1">{{ formatDate(conv.created_at) }}</p>
              </div>
            </div>
          </div>
        </aside>
      </div>
    </main>

    <div v-if="showNewNotebookModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50" @click.self="showNewNotebookModal = false">
      <div class="bg-white rounded-2xl p-8 max-w-md w-full mx-4 shadow-[0_8px_24px_rgba(0,0,0,0.12)]">
        <h3 class="text-xl font-bold text-[#2B5AA8] mb-6">NOVO NOTEBOOK</h3>
        <input v-model="newNotebookName" @keyup.enter="createNotebook" class="w-full px-5 py-3 border border-[#E0E0E0] rounded-[24px] mb-6 bg-white text-[#2C2C2C] text-sm shadow-[0_2px_6px_rgba(0,0,0,0.05)] focus:outline-none focus:border-[#2B7DE9] focus:shadow-[0_2px_8px_rgba(43,125,233,0.15)] transition-all" placeholder="Nome do notebook"/>
        <div class="flex gap-3">
          <button @click="createNotebook" :disabled="!newNotebookName.trim()" class="flex-1 px-4 py-2 bg-primary hover:bg-primary/90 text-white rounded-lg font-bold disabled:opacity-50">Criar</button>
          <button @click="showNewNotebookModal = false" class="px-4 py-2 bg-slate-200 dark:bg-slate-700 hover:bg-slate-300 dark:hover:bg-slate-600 text-[#0e141b] dark:text-white rounded-lg font-bold">Cancelar</button>
        </div>
      </div>
    </div>

    <div v-if="showRenameModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50" @click.self="showRenameModal = false">
      <div class="bg-white rounded-2xl p-8 max-w-md w-full mx-4 shadow-[0_8px_24px_rgba(0,0,0,0.12)]">
        <h3 class="text-xl font-bold text-[#2B5AA8] mb-6">RENOMEAR NOTEBOOK</h3>
        <input v-model="renameNotebookName" @keyup.enter="renameNotebook" class="w-full px-5 py-3 border border-[#E0E0E0] rounded-[24px] mb-6 bg-white text-[#2C2C2C] text-sm shadow-[0_2px_6px_rgba(0,0,0,0.05)] focus:outline-none focus:border-[#2B7DE9] focus:shadow-[0_2px_8px_rgba(43,125,233,0.15)] transition-all" placeholder="Nome do notebook"/>
        <div class="flex gap-3">
          <button @click="renameNotebook" :disabled="!renameNotebookName.trim()" class="flex-1 px-4 py-2 bg-primary hover:bg-primary/90 text-white rounded-lg font-bold disabled:opacity-50">Renomear</button>
          <button @click="showRenameModal = false" class="px-4 py-2 bg-slate-200 dark:bg-slate-700 hover:bg-slate-300 dark:hover:bg-slate-600 text-[#0e141b] dark:text-white rounded-lg font-bold">Cancelar</button>
        </div>
      </div>
    </div>

    <div v-if="showUploadModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50" @click.self="showUploadModal = false">
      <div :class="['bg-white rounded-2xl p-6 shadow-[0_8px_24px_rgba(0,0,0,0.12)] max-h-[85vh] overflow-y-auto', uploadTab === 'estante' ? 'max-w-4xl w-full mx-4' : 'max-w-lg w-full mx-4']">
        <h3 class="text-xl font-bold text-[#2B5AA8] mb-6">ADICIONAR FONTE</h3>
        
        <div class="flex gap-2 mb-4">
          <button @click="uploadTab = 'file'" :class="['flex-1 px-3 py-2 rounded-lg text-xs font-medium', uploadTab === 'file' ? 'bg-primary/10 text-primary' : 'bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400']">Arquivo</button>
          <button @click="uploadTab = 'link'" :class="['flex-1 px-3 py-2 rounded-lg text-xs font-medium', uploadTab === 'link' ? 'bg-primary/10 text-primary' : 'bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400']">Link</button>
          <button @click="selectEstanteTab" :class="['flex-1 px-3 py-2 rounded-lg text-xs font-medium', uploadTab === 'estante' ? 'bg-primary/10 text-primary' : 'bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400']">Estante</button>
        </div>

        <div v-if="uploadTab === 'file'">
          <input type="file" @change="handleFileUpload" multiple accept=".pdf,.txt,.docx" ref="fileInput" class="w-full mb-4 text-sm text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-primary file:text-white hover:file:bg-primary/90"/>
          <div v-if="selectedFiles.length" class="mb-4">
            <p class="text-sm text-slate-600 dark:text-slate-400">{{ selectedFiles.length }} file(s) selected</p>
          </div>
          <div class="flex gap-3">
            <button @click="uploadFiles" :disabled="!selectedFiles.length || uploading" class="flex-1 px-4 py-2 bg-primary hover:bg-primary/90 text-white rounded-lg font-bold disabled:opacity-50">{{ uploading ? 'Enviando...' : 'Enviar' }}</button>
            <button @click="showUploadModal = false" class="px-4 py-2 bg-slate-200 dark:bg-slate-700 hover:bg-slate-300 dark:hover:bg-slate-600 text-[#0e141b] dark:text-white rounded-lg font-bold">Cancelar</button>
          </div>
        </div>

        <div v-else-if="uploadTab === 'link'">
          <textarea v-model="linkUrls" rows="6" placeholder="Cole os links aqui, um por linha:\nhttps://example.com\nhttps://another-site.com" class="w-full p-3 border border-slate-200 dark:border-slate-800 rounded-lg mb-4 bg-white dark:bg-slate-800 text-[#0e141b] dark:text-white resize-none"></textarea>
          <div class="flex gap-3">
            <button @click="addLinks" :disabled="!linkUrls.trim() || uploading" class="flex-1 px-4 py-2 bg-primary hover:bg-primary/90 text-white rounded-lg font-bold disabled:opacity-50">{{ uploading ? 'Adicionando...' : 'Adicionar Links' }}</button>
            <button @click="closeUploadModal" class="px-4 py-2 bg-slate-200 dark:bg-slate-700 hover:bg-slate-300 dark:hover:bg-slate-600 text-[#0e141b] dark:text-white rounded-lg font-bold">Cancelar</button>
          </div>
        </div>

        <div v-else-if="uploadTab === 'estante'" class="h-96">
          <div class="flex h-full gap-4">
            <!-- Sidebar Navigation -->
            <div class="w-72 flex flex-col border-r border-slate-200 pr-4">
              <div v-if="!selectedArea" class="flex-1">
                <h4 class="text-base font-bold text-slate-800 mb-3 flex items-center gap-2">
                  <span class="material-symbols-outlined text-primary text-lg">school</span>
                  Áreas Tecnológicas
                </h4>
                <div v-if="uploading && !estanteAreas.length" class="flex items-center justify-center py-12">
                  <div class="text-center">
                    <div class="animate-spin w-6 h-6 border-2 border-primary border-t-transparent rounded-full mx-auto mb-2"></div>
                    <p class="text-sm text-slate-500">Carregando...</p>
                  </div>
                </div>
                <div v-else class="space-y-1 overflow-y-auto max-h-80">
                  <button v-for="area in estanteAreas" :key="area.id" @click="selectArea(area)" class="w-full p-2 text-left rounded-lg hover:bg-primary/5 transition-colors group">
                    <div class="font-medium text-sm text-slate-800 group-hover:text-primary">{{ area.nome }}</div>
                  </button>
                </div>
              </div>

              <div v-else-if="!selectedModalidade" class="flex-1">
                <div class="flex items-center gap-2 mb-3">
                  <button @click="selectedArea = null" class="text-primary hover:text-primary/80 text-sm font-medium flex items-center gap-1">
                    <span class="material-symbols-outlined text-sm">←</span> Voltar
                  </button>
                </div>
                <h4 class="text-base font-bold text-slate-800 mb-1">{{ selectedArea.nome }}</h4>
                <p class="text-xs text-slate-500 mb-3">Modalidades</p>
                <div class="space-y-1 overflow-y-auto max-h-72">
                  <button v-for="modalidade in estanteModalidades" :key="modalidade.id" @click="selectModalidade(modalidade)" class="w-full p-2 text-left rounded-lg hover:bg-primary/5 transition-colors group">
                    <div class="font-medium text-sm text-slate-800 group-hover:text-primary">{{ modalidade.nome }}</div>
                    <div class="text-xs text-slate-500">{{ modalidade.sigla }}</div>
                  </button>
                </div>
              </div>

              <div v-else class="flex-1 flex flex-col">
                <div class="flex items-center gap-2 mb-3">
                  <button @click="selectedModalidade = null; estanteLivros = []" class="text-primary hover:text-primary/80 text-sm font-medium flex items-center gap-1">
                    <span class="material-symbols-outlined text-sm">←</span> Voltar
                  </button>
                </div>
                <h4 class="text-base font-bold text-slate-800 mb-1">{{ selectedModalidade.nome }}</h4>
                <p class="text-xs text-slate-500 mb-4">{{ selectedArea.nome }}</p>
                <div class="mt-auto space-y-2">
                  <button @click="addSelectedLivros" :disabled="!selectedLivros.length || uploading" class="w-full px-3 py-2 bg-primary hover:bg-primary/90 text-white rounded-lg font-medium disabled:opacity-50 text-sm">
                    {{ uploading ? 'Adicionando...' : selectedLivros.length ? `Adicionar ${selectedLivros.length} Livro${selectedLivros.length > 1 ? 's' : ''}` : 'Selecione livros' }}
                  </button>
                  <button @click="closeUploadModal" class="w-full px-3 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-lg font-medium text-sm">
                    Cancelar
                  </button>
                </div>
              </div>
            </div>

            <!-- Books Grid -->
            <div class="flex-1 flex flex-col">
              <div v-if="selectedModalidade">
                <div class="flex items-center justify-between mb-3">
                  <h4 class="text-base font-bold text-slate-800">Livros Disponíveis</h4>
                  <span class="text-xs text-slate-500 bg-slate-100 px-2 py-1 rounded">{{ estanteLivros.length }} livros</span>
                </div>
                <div class="overflow-y-auto flex-1">
                  <div class="grid grid-cols-1 gap-3">
                    <div v-for="livro in estanteLivros" :key="livro.id" @click="toggleLivroSelection(livro)" :class="['flex gap-3 p-3 rounded-lg cursor-pointer transition-all', isLivroSelected(livro) ? 'border-2 border-primary bg-primary/10 shadow-md' : 'border border-slate-200 hover:border-primary/30 hover:bg-primary/5']">
                      <img :src="livro.thumbnailLink" :alt="livro.nome" class="w-12 h-16 object-cover rounded shadow-sm flex-shrink-0" onerror="this.style.display='none'"/>
                      <div class="flex-1 min-w-0">
                        <div :class="['font-medium text-sm leading-tight mb-1', isLivroSelected(livro) ? 'text-primary' : 'text-slate-800']">{{ livro.nome }}</div>
                        <div class="text-xs text-slate-500">{{ livro.curso }}</div>
                        <div class="text-xs text-slate-400 mt-1">{{ livro.areaTecnologica }}</div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
              <div v-else class="flex items-center justify-center h-full">
                <div class="text-center text-slate-400">
                  <span class="material-symbols-outlined text-4xl mb-2">menu_book</span>
                  <p class="text-sm">Selecione uma modalidade para ver os livros</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
import { marked } from 'marked'

const API_URL = 'http://localhost:8000'

marked.setOptions({
  breaks: true,
  gfm: true
})

export default {
  data() {
    return {
      notebooks: [],
      currentNotebook: null,
      conversations: [],
      currentConversation: null,
      currentTab: 'summary',
      summary: '',
      summaryLoading: false,
      showNewNotebookModal: false,
      showUploadModal: false,
      showRenameModal: false,
      showConversationsSidebar: false,
      uploadTab: 'file',
      newNotebookName: '',
      renameNotebookId: null,
      renameNotebookName: '',
      notebookMenuOpen: null,
      selectedFiles: [],
      linkUrls: '',
      sources: [],
      messages: [],
      userMessage: '',
      uploading: false,
      sending: false,
      summaryButtonHighlighted: false,
      // Estante de Livros
      estanteAreas: [],
      estanteModalidades: [],
      estanteLivros: [],
      selectedArea: null,
      selectedModalidade: null,
      selectedLivros: [],
      estanteCache: this.loadEstanteCache()
    }
  },
  mounted() {
    this.loadNotebooks()
    document.addEventListener('click', this.closeNotebookMenu)
  },
  beforeUnmount() {
    document.removeEventListener('click', this.closeNotebookMenu)
  },
  methods: {
    async loadNotebooks() {
      try {
        const response = await axios.get(`${API_URL}/notebooks`)
        this.notebooks = response.data
      } catch (error) {
        console.error('Error loading notebooks:', error)
      }
    },
    async createNotebook() {
      if (!this.newNotebookName.trim()) return
      try {
        const response = await axios.post(`${API_URL}/notebooks`, { name: this.newNotebookName })
        this.notebooks.push(response.data)
        this.selectNotebook(response.data.id)
        this.newNotebookName = ''
        this.showNewNotebookModal = false
      } catch (error) {
        alert('Erro ao criar notebook')
      }
    },
    toggleNotebookMenu(id) {
      event.stopPropagation()
      this.notebookMenuOpen = this.notebookMenuOpen === id ? null : id
    },
    closeNotebookMenu(event) {
      if (!event.target.closest('.relative')) {
        this.notebookMenuOpen = null
      }
    },
    startRenameNotebook(notebook) {
      this.renameNotebookId = notebook.id
      this.renameNotebookName = notebook.name
      this.showRenameModal = true
      this.notebookMenuOpen = null
    },
    async renameNotebook() {
      if (!this.renameNotebookName.trim() || !this.renameNotebookId) return
      try {
        await axios.put(`${API_URL}/notebooks/${this.renameNotebookId}`, { name: this.renameNotebookName })
        const notebook = this.notebooks.find(nb => nb.id === this.renameNotebookId)
        if (notebook) notebook.name = this.renameNotebookName
        this.showRenameModal = false
        this.renameNotebookId = null
        this.renameNotebookName = ''
      } catch (error) {
        alert('Erro ao renomear notebook')
      }
    },
    async confirmDeleteNotebook(id) {
      if (!confirm('Deletar este notebook? Esta ação não pode ser desfeita.')) return
      try {
        await axios.delete(`${API_URL}/notebooks/${id}`)
        this.notebooks = this.notebooks.filter(nb => nb.id !== id)
        if (this.currentNotebook === id) {
          this.currentNotebook = null
          this.sources = []
          this.messages = []
        }
        this.notebookMenuOpen = null
      } catch (error) {
        alert('Erro ao deletar notebook')
      }
    },
    async selectNotebook(id) {
      this.currentNotebook = id
      this.currentTab = 'summary'
      await this.loadSources()
      await this.loadConversations()
      await this.loadSummary()
      if (this.conversations.length > 0) {
        this.selectConversation(this.conversations[0].id)
      } else {
        await this.createNewConversation()
      }
    },
    async loadSummary() {
      if (!this.currentNotebook) return
      try {
        const response = await axios.get(`${API_URL}/notebooks/${this.currentNotebook}/summary`)
        this.summary = response.data.summary
      } catch (error) {
        console.error('Error loading summary:', error)
      }
    },
    async generateSummary() {
      if (!this.currentNotebook) return
      this.summaryLoading = true
      try {
        const response = await axios.post(`${API_URL}/notebooks/${this.currentNotebook}/generate-summary`)
        this.summary = response.data.summary
      } catch (error) {
        console.error('Error generating summary:', error)
        this.summary = 'Erro ao gerar resumo. Tente novamente.'
      } finally {
        this.summaryLoading = false
      }
    },
    async loadConversations() {
      if (!this.currentNotebook) return
      try {
        const response = await axios.get(`${API_URL}/notebooks/${this.currentNotebook}/conversations`)
        this.conversations = response.data
      } catch (error) {
        console.error('Error loading conversations:', error)
      }
    },
    async createNewConversation() {
      if (!this.currentNotebook) return
      try {
        const title = `Conversa ${this.conversations.length + 1}`
        const response = await axios.post(`${API_URL}/notebooks/${this.currentNotebook}/conversations`, { title })
        this.conversations.unshift(response.data)
        this.selectConversation(response.data.id)
      } catch (error) {
        alert('Erro ao criar conversa')
      }
    },
    async selectConversation(id) {
      this.currentConversation = id
      await this.loadChatHistory()
    },
    async deleteConversation(id) {
      if (!confirm('Deletar esta conversa?')) return
      try {
        await axios.delete(`${API_URL}/conversations/${id}`)
        this.conversations = this.conversations.filter(c => c.id !== id)
        if (this.currentConversation === id) {
          if (this.conversations.length > 0) {
            this.selectConversation(this.conversations[0].id)
          } else {
            await this.createNewConversation()
          }
        }
      } catch (error) {
        alert('Erro ao deletar conversa')
      }
    },
    async loadSources() {
      if (!this.currentNotebook) return
      try {
        const response = await axios.get(`${API_URL}/notebooks/${this.currentNotebook}/sources`)
        this.sources = response.data.map(s => ({ ...s, enabled: true }))
      } catch (error) {
        console.error('Error loading sources:', error)
      }
    },
    async loadChatHistory() {
      if (!this.currentConversation) return
      try {
        const response = await axios.get(`${API_URL}/conversations/${this.currentConversation}/messages`)
        this.messages = response.data.map(msg => ({
          type: msg.role === 'user' ? 'user' : 'assistant',
          content: msg.content,
          sources: msg.sources
        }))
        this.scrollToBottom()
      } catch (error) {
        console.error('Error loading chat history:', error)
      }
    },
    handleFileUpload(event) {
      this.selectedFiles = Array.from(event.target.files)
    },
    async uploadFiles() {
      if (!this.selectedFiles.length || !this.currentNotebook) return
      
      this.uploading = true
      const formData = new FormData()
      this.selectedFiles.forEach(file => formData.append('files', file))

      try {
        await axios.post(`${API_URL}/notebooks/${this.currentNotebook}/upload`, formData)
        await this.loadSources()
        this.highlightSummaryButton()
        this.selectedFiles = []
        this.showUploadModal = false
        this.$refs.fileInput.value = ''
      } catch (error) {
        alert('Erro ao enviar arquivos')
      } finally {
        this.uploading = false
      }
    },
    async addLinks() {
      if (!this.linkUrls.trim() || !this.currentNotebook) return
      
      const urls = this.linkUrls.split('\n').map(url => url.trim()).filter(url => url.length > 0)
      if (!urls.length) return
      
      this.uploading = true
      try {
        for (const url of urls) {
          await axios.post(`${API_URL}/notebooks/${this.currentNotebook}/add-link`, { url })
        }
        await this.loadSources()
        this.highlightSummaryButton()
        this.linkUrls = ''
        this.showUploadModal = false
      } catch (error) {
        alert('Erro ao adicionar links: ' + (error.response?.data?.detail || error.message))
      } finally {
        this.uploading = false
      }
    },
    closeUploadModal() {
      this.showUploadModal = false
      this.linkUrls = ''
      this.resetEstanteState()
    },
    resetEstanteState() {
      this.estanteModalidades = []
      this.estanteLivros = []
      this.selectedArea = null
      this.selectedModalidade = null
      this.selectedLivros = []
    },
    loadEstanteCache() {
      const cached = localStorage.getItem('estanteCache')
      return cached ? JSON.parse(cached) : { areas: null, modalidades: {} }
    },
    saveEstanteCache() {
      localStorage.setItem('estanteCache', JSON.stringify(this.estanteCache))
    },
    async selectEstanteTab() {
      this.uploadTab = 'estante'
      if (!this.estanteCache.areas) {
        await this.loadEstanteAreas()
      } else {
        this.estanteAreas = this.estanteCache.areas
      }
    },
    async loadEstanteAreas() {
      this.uploading = true
      try {
        const response = await axios.get(`${API_URL}/estante/areas`)
        this.estanteAreas = response.data
        this.estanteCache.areas = response.data
        this.saveEstanteCache()
      } catch (error) {
        alert('Erro ao carregar áreas: ' + (error.response?.data?.detail || error.message))
      } finally {
        this.uploading = false
      }
    },
    async selectArea(area) {
      this.selectedArea = area
      
      if (this.estanteCache.modalidades[area.id]) {
        this.estanteModalidades = this.estanteCache.modalidades[area.id]
        return
      }
      
      this.uploading = true
      try {
        const response = await axios.get(`${API_URL}/estante/areas/${area.id}/modalidades`)
        this.estanteModalidades = response.data
        this.estanteCache.modalidades[area.id] = response.data
        this.saveEstanteCache()
      } catch (error) {
        alert('Erro ao carregar modalidades: ' + (error.response?.data?.detail || error.message))
      } finally {
        this.uploading = false
      }
    },
    async selectModalidade(modalidade) {
      this.selectedModalidade = modalidade
      this.uploading = true
      try {
        const response = await axios.get(`${API_URL}/estante/areas/${this.selectedArea.id}/modalidades/${modalidade.id}/livros`)
        console.log('API Response:', response.data)
        this.estanteLivros = response.data?.data || []
      } catch (error) {
        alert('Erro ao carregar livros: ' + (error.response?.data?.detail || error.message))
      } finally {
        this.uploading = false
      }
    },
    toggleLivroSelection(livro) {
      const index = this.selectedLivros.findIndex(l => l.id === livro.id)
      if (index > -1) {
        this.selectedLivros.splice(index, 1)
      } else {
        this.selectedLivros.push(livro)
      }
    },
    isLivroSelected(livro) {
      return this.selectedLivros.some(l => l.id === livro.id)
    },
    async addSelectedLivros() {
      if (!this.selectedLivros.length || !this.currentNotebook) return
      
      this.uploading = true
      try {
        await axios.post(`${API_URL}/notebooks/${this.currentNotebook}/add-estante-livros`, {
          livros: this.selectedLivros
        })
        
        await this.loadSources()
        this.highlightSummaryButton()
        
        this.showUploadModal = false
        this.resetEstanteState()
      } catch (error) {
        alert('Erro ao adicionar livros: ' + (error.response?.data?.detail || error.message))
      } finally {
        this.uploading = false
      }
    },
    async sendMessage() {
      if (!this.userMessage.trim() || !this.currentConversation) return

      const enabledSources = this.sources.filter(s => s.enabled).map(s => s.name)
      const message = this.userMessage
      this.messages.push({ type: 'user', content: message })
      this.userMessage = ''
      this.sending = true
      this.scrollToBottom()

      try {
        const response = await axios.post(`${API_URL}/conversations/${this.currentConversation}/chat`, { 
          message,
          conversation_id: this.currentConversation,
          enabled_sources: enabledSources
        })
        this.messages.push({ type: 'assistant', content: response.data.response, sources: response.data.sources })
      } catch (error) {
        this.messages.push({ type: 'assistant', content: 'Erro: ' + error.message })
      } finally {
        this.sending = false
        this.scrollToBottom()
      }
    },
    getFileIcon(filename) {
      if (filename.startsWith('http')) return { icon: 'link', color: 'text-primary' }
      if (filename.endsWith('.pdf')) return { icon: 'picture_as_pdf', color: 'text-red-500' }
      if (filename.endsWith('.docx')) return { icon: 'article', color: 'text-blue-600' }
      return { icon: 'description', color: 'text-slate-500' }
    },
    canViewSource(source) {
      return source.type === 'link' || source.type === 'estante' || source.view_url
    },
    viewSource(source) {
      if (source.view_url) {
        window.open(source.view_url, '_blank')
      } else if (source.type === 'link') {
        window.open(source.name, '_blank')
      }
    },
    scrollToBottom() {
      this.$nextTick(() => {
        const container = this.$refs.chatContainer
        if (container) container.scrollTop = container.scrollHeight
      })
    },
    renderMarkdown(text) {
      return marked.parse(text)
    },
    highlightSummaryButton() {
      this.summaryButtonHighlighted = true
      setTimeout(() => {
        this.summaryButtonHighlighted = false
      }, 3000)
    },
    formatDate(dateStr) {
      const date = new Date(dateStr)
      const now = new Date()
      const diff = now - date
      const days = Math.floor(diff / (1000 * 60 * 60 * 24))
      
      if (days === 0) return 'Hoje'
      if (days === 1) return 'Ontem'
      if (days < 7) return `${days} dias atrás`
      return date.toLocaleDateString('pt-BR')
    }
  }
}
</script>

<style>
@import url('https://fonts.googleapis.com/css2?family=Open+Sans:wght@400;600;700&display=swap');

* {
  font-family: 'Open Sans', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

.prose {
  color: #2C2C2C;
  line-height: 1.6;
}
.prose h1, .prose h2, .prose h3, .prose h4 {
  color: #2B5AA8;
  font-weight: 700;
  margin-top: 1.2em;
  margin-bottom: 0.6em;
}
.prose h1 { font-size: 1.75em; }
.prose h2 { font-size: 1.5em; }
.prose h3 { font-size: 1.25em; }
.prose p {
  margin-bottom: 1em;
  line-height: 1.6;
}
.prose ul, .prose ol {
  margin-left: 1.5em;
  margin-bottom: 1em;
}
.prose li {
  margin-bottom: 0.5em;
}
.prose code {
  background: #F5F5F5;
  color: #2B5AA8;
  padding: 0.2em 0.5em;
  border-radius: 6px;
  font-size: 0.9em;
  font-family: 'Courier New', monospace;
}
.prose pre {
  background: #F5F5F5;
  padding: 1.25em;
  border-radius: 12px;
  overflow-x: auto;
  margin-bottom: 1em;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}
.prose pre code {
  background: none;
  padding: 0;
}
.prose strong {
  font-weight: 600;
  color: #2B5AA8;
}
.prose a {
  color: #2B7DE9;
  text-decoration: underline;
  transition: color 0.2s ease;
}
.prose a:hover {
  color: #1E4A8F;
}
.prose blockquote {
  border-left: 4px solid #4A8FE7;
  padding-left: 1.25em;
  margin-left: 0;
  font-style: italic;
  color: #666666;
}
</style>
