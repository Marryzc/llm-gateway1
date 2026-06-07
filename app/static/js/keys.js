function keysApp() {
    return {
        keys: [],

        async loadKeys() {
            try {
                this.keys = await apiFetch('/keys');
            } catch (e) {
                console.error('Failed to load keys:', e);
            }
        },

        async createKey() {
            const name = prompt('请输入 Key 名称：');
            if (!name) return;

            const result = await apiFetch('/keys', {
                method: 'POST',
                body: JSON.stringify({ name }),
            });
            alert(`Key 已创建，请妥善保存（仅显示一次）：\n${result.key}`);
            await this.loadKeys();
        },
    };
}
