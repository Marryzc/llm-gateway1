function connectionsApp() {
    return {
        connections: [],

        async loadConnections() {
            try {
                this.connections = await apiFetch('/connections');
            } catch (e) {
                console.error('Failed to load connections:', e);
            }
        },
    };
}
