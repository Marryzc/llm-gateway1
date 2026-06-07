const PROVIDER_DEFAULTS = {
    openai: 'https://api.openai.com/v1',
    anthropic: 'https://api.anthropic.com',
    deepseek: 'https://api.deepseek.com/v1',
    dashscope: 'https://dashscope.aliyuncs.com/compatible-mode/v1',
    zhipu: 'https://open.bigmodel.cn/api/paas/v4',
    custom: '',
};

function connectionFormApp() {
    return {
        connectionId: window.location.pathname.split('/').pop(),
        form: {
            name: '',
            provider: 'openai',
            base_url: PROVIDER_DEFAULTS.openai,
            api_key: '',
            modelsText: '',
        },

        init() {
            if (this.connectionId && this.connectionId !== 'new') {
                this.loadConnection();
            }
        },

        onProviderChange() {
            this.form.base_url = PROVIDER_DEFAULTS[this.form.provider] || '';
        },

        async loadConnection() {
            const conn = await apiFetch(`/connections/${this.connectionId}`);
            this.form = {
                name: conn.name,
                provider: conn.provider,
                base_url: conn.base_url,
                api_key: '',
                modelsText: conn.models.join(', '),
            };
        },

        async submit() {
            const payload = {
                name: this.form.name,
                provider: this.form.provider,
                base_url: this.form.base_url || null,
                api_key: this.form.api_key || null,
                models: this.form.modelsText.split(',').map(s => s.trim()).filter(Boolean),
            };

            if (this.connectionId && this.connectionId !== 'new') {
                await apiFetch(`/connections/${this.connectionId}`, {
                    method: 'PUT',
                    body: JSON.stringify({ ...payload, keep_api_key: !payload.api_key }),
                });
            } else {
                await apiFetch('/connections', {
                    method: 'POST',
                    body: JSON.stringify(payload),
                });
            }
            window.location.href = '/connections';
        },

        async testConnection() {
            if (!this.connectionId || this.connectionId === 'new') {
                alert('请先保存连接后再测试');
                return;
            }
            const result = await apiFetch(`/connections/${this.connectionId}/test`, { method: 'POST' });
            alert(result.message);
        },
    };
}
