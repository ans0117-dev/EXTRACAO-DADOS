document.addEventListener('DOMContentLoaded', () => {
    const resourceEl = document.getElementById('resource');
    const refreshBtn = document.getElementById('refresh');
    const listArea = document.getElementById('list-area');
    const jsonInput = document.getElementById('json-input');
    const createBtn = document.getElementById('create');
    const updateBtn = document.getElementById('update');
    const clearBtn = document.getElementById('clear');
    const msgEl = document.getElementById('msg');

    const keyMap = { zonas: 'codigo', precos: 'id', cidades: 'id' };

    refreshBtn.addEventListener('click', loadList);
    resourceEl.addEventListener('change', loadList);
    createBtn.addEventListener('click', onCreate);
    updateBtn.addEventListener('click', onUpdate);
    clearBtn.addEventListener('click', () => { jsonInput.value = ''; msg(''); });

    loadList();

    function apiHeaders() {
        const key = document.getElementById('api-key').value.trim();
        const h = { 'Accept': 'application/json' };
        if (key) h['x-api-key'] = key;
        return h;
    }

    async function loadList() {
        const resName = resourceEl.value;
        listArea.innerText = 'Carregando...';
        try {
            const res = await fetch(`/${resName}?limit=200`, { headers: apiHeaders() });
            if (!res.ok) throw new Error('Erro: ' + res.status);
            const data = await res.json();
            renderList(resName, data);
            msg('');
        } catch (e) { listArea.innerText = ''; msg('' + e) }
    }

    function renderList(resName, data) {
        if (!Array.isArray(data) || data.length === 0) { listArea.innerText = 'Nenhum registro.'; return }
        const cols = Object.keys(data[0]);
        const tbl = document.createElement('table');
        const thead = document.createElement('thead');
        const hr = document.createElement('tr');
        cols.forEach(c => { const th = document.createElement('th'); th.textContent = c; hr.appendChild(th); });
        const thActions = document.createElement('th'); thActions.textContent = 'Ações'; hr.appendChild(thActions);
        thead.appendChild(hr); tbl.appendChild(thead);
        const tbody = document.createElement('tbody');
        data.forEach(row => {
            const tr = document.createElement('tr');
            cols.forEach(c => { const td = document.createElement('td'); td.textContent = row[c] ?? ''; tr.appendChild(td); });
            const tdAct = document.createElement('td'); tdAct.className = 'actions';
            const btnEdit = document.createElement('button'); btnEdit.textContent = 'Editar'; btnEdit.addEventListener('click', () => { jsonInput.value = JSON.stringify(row, null, 2); msg(''); });
            const btnDel = document.createElement('button'); btnDel.textContent = 'Excluir'; btnDel.addEventListener('click', () => onDelete(resName, row));
            tdAct.appendChild(btnEdit); tdAct.appendChild(btnDel); tr.appendChild(tdAct);
            tbody.appendChild(tr);
        });
        tbl.appendChild(tbody);
        listArea.innerHTML = ''; listArea.appendChild(tbl);
    }

    async function onCreate() {
        const resName = resourceEl.value;
        let obj;
        try { obj = JSON.parse(jsonInput.value); } catch (e) { return msg('JSON inválido: ' + e) }
        try {
            const res = await fetch(`/${resName}`, { method: 'POST', headers: { ...apiHeaders(), 'Content-Type': 'application/json' }, body: JSON.stringify(obj) });
            if (!res.ok) { const t = await res.text(); throw new Error(res.status + ' ' + t) }
            msg('Criado com sucesso'); jsonInput.value = ''; loadList();
        } catch (e) { msg('Erro criar: ' + e) }
    }

    async function onUpdate() {
        const resName = resourceEl.value;
        let obj;
        try { obj = JSON.parse(jsonInput.value); } catch (e) { return msg('JSON inválido: ' + e) }
        const key = keyMap[resName];
        if (!(key in obj)) return msg(`Objeto precisa conter a chave primária '${key}' para atualizar`);
        const id = obj[key];
        try {
            const res = await fetch(`/${resName}/${encodeURIComponent(id)}`, { method: 'PUT', headers: { ...apiHeaders(), 'Content-Type': 'application/json' }, body: JSON.stringify(obj) });
            if (!res.ok) { const t = await res.text(); throw new Error(res.status + ' ' + t) }
            msg('Atualizado com sucesso'); jsonInput.value = ''; loadList();
        } catch (e) { msg('Erro atualizar: ' + e) }
    }

    async function onDelete(resName, row) {
        const key = keyMap[resName];
        const id = row[key];
        if (!confirm(`Confirma excluir ${resName} ${key}=${id}?`)) return;
        try {
            const res = await fetch(`/${resName}/${encodeURIComponent(id)}`, { method: 'DELETE', headers: apiHeaders() });
            if (!res.ok) { const t = await res.text(); throw new Error(res.status + ' ' + t) }
            msg('Excluído'); loadList();
        } catch (e) { msg('Erro excluir: ' + e) }
    }

    function msg(m) { msgEl.textContent = m }

});
