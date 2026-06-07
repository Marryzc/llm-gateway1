function dashboardApp() {
    return {
        summary: {
            today_total_tokens: 0,
            today_request_count: 0,
            today_error_rate: 0,
            by_connection: [],
        },
        eventSource: null,

        async init() {
            await this.loadSummary();
            this.connectSSE();
        },

        async loadSummary() {
            try {
                this.summary = await apiFetch('/usage/summary');
            } catch (e) {
                console.error('Failed to load summary:', e);
            }
        },

        connectSSE() {
            const token = getToken();
            if (!token) return;

            this.eventSource = new EventSource(`/api/v1/usage/stream?token=${token}`);
            this.eventSource.addEventListener('usage_update', (event) => {
                this.summary = JSON.parse(event.data);
            });
        },
    };
}
