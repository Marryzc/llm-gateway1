function playgroundApp() {
    return {
        connections: [],
        connectionId: '',
        model: '',
        stream: true,
        input: '',
        messages: [],
        lastUsage: { prompt_tokens: 0, completion_tokens: 0, total_tokens: 0 },
        sessionTotal: 0,

        get availableModels() {
            const conn = this.connections.find(c => c.id === this.connectionId);
            return conn ? conn.models : [];
        },

        async init() {
            this.connections = await apiFetch('/connections');
        },

        async send() {
            if (!this.input.trim() || !this.connectionId || !this.model) return;

            this.messages.push({ role: 'user', content: this.input });
            const userInput = this.input;
            this.input = '';

            const payload = {
                model: this.model,
                messages: this.messages,
                stream: this.stream,
            };

            // TODO: implement streaming playground chat
            this.messages.push({ role: 'assistant', content: '(Playground 对话功能待完善)' });
        },
    };
}
