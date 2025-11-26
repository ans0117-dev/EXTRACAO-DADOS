// report.js - lógico para interagir com /report endpoints
document.addEventListener('DOMContentLoaded', () => {
    const tablesEl = document.getElementById('tables');
    const colsEl = document.getElementById('columns');
    const previewBtn = document.getElementById('preview');
    const genBtn = document.getElementById('generate');
    const reloadBtn = document.getElementById('reload-schema');
    const previewArea = document.getElementById('preview-area');

    reloadBtn.addEventListener('click', loadSchema);
    tablesEl.addEventListener('change', onTableChange);
    previewBtn.addEventListener('click', onPreview);
    genBtn.addEventListener('click', onGenerate);

    loadSchema();

    function apiHeaders() {
        const key = document.getElementById('api-key').value.trim();
        const h = { 'Accept': 'application/json' };
        if (key) h['x-api-key'] = key;
        return h;
    }

    async function loadSchema() {
        tablesEl.innerHTML = '';
        colsEl.innerHTML = 'Carregando...';
        try {
            const res = await fetch('/report/schema', { headers: apiHeaders() });
            if (!res.ok) throw new Error('Falha ao carregar schema: ' + res.status);
            const schema = await res.json();

            // aliases: nomes "amigáveis" mostrados na UI -> nome real da tabela no DB
            const aliases = {
                'zonas': 'zonas_tarifarias',
                'precos': 'precos_por_peso',
                'cidades': 'cidades'
            };

            // preferir mostrar nomes amigáveis quando possível
            const added = new Set();
            Object.entries(aliases).forEach(([friendly, real]) => {
                if (schema[real]) {
                    const opt = document.createElement('option'); opt.value = real; opt.textContent = friendly;
                    tablesEl.appendChild(opt); added.add(real);
                }
            });

            // adicionar demais tabelas não mapeadas
            Object.keys(schema).sort().forEach(t => {
                if (!added.has(t)) {
                    const opt = document.createElement('option'); opt.value = t; opt.textContent = t;
                    tablesEl.appendChild(opt);
                }
            });

            const count = tablesEl.options.length;
            colsEl.innerHTML = count ? 'Selecione a tabela...' : 'Nenhuma tabela encontrada.';
            if (count) onTableChange();
        } catch (err) {
            colsEl.innerText = '' + err;
        }
    }

    function onTableChange() {
        const table = tablesEl.value;
        if (!table) { colsEl.innerText = 'Nenhuma tabela selecionada.'; return }
        fetch('/report/schema', { headers: apiHeaders() }).then(r => r.json()).then(schema => {
            const cols = schema[table] || [];
            if (cols.length === 0) { colsEl.innerText = 'Tabela vazia ou sem colunas.'; return }
            colsEl.innerHTML = '';
            cols.forEach(c => {
                const id = 'col-' + c.replace(/[^a-z0-9_]/gi, '_');
                const cb = document.createElement('input'); cb.type = 'checkbox'; cb.id = id; cb.value = c; cb.checked = true;
                const lbl = document.createElement('label'); lbl.style.display = 'block';
                lbl.appendChild(cb); lbl.appendChild(document.createTextNode(' ' + c));
                colsEl.appendChild(lbl);
            });
        }).catch(e => { colsEl.innerText = '' + e })
    }

    async function onPreview() {
        const table = tablesEl.value; if (!table) return alert('Selecione tabela');
        const cols = Array.from(colsEl.querySelectorAll('input[type=checkbox]:checked')).map(i => i.value);
        const q = new URL('/report/preview', location.origin);
        q.searchParams.set('table', table);
        if (cols.length) q.searchParams.set('cols', cols.join(','));
        q.searchParams.set('limit', '30');
        previewArea.innerText = 'Carregando...';
        try {
            const res = await fetch(q.toString(), { headers: apiHeaders() });
            if (!res.ok) throw new Error('Erro: ' + res.status);
            const data = await res.json();
            renderPreview(data);
        } catch (e) { previewArea.innerText = '' + e }
    }

    function renderPreview(data) {
        if (!Array.isArray(data) || data.length === 0) { previewArea.innerText = 'Nenhuma linha retornada.'; return }
        const tbl = document.createElement('table');
        const thead = document.createElement('thead');
        const headerRow = document.createElement('tr');
        Object.keys(data[0]).forEach(k => { const th = document.createElement('th'); th.textContent = k; headerRow.appendChild(th) });
        thead.appendChild(headerRow); tbl.appendChild(thead);
        const tbody = document.createElement('tbody');
        data.forEach(row => {
            const tr = document.createElement('tr');
            Object.keys(data[0]).forEach(k => { const td = document.createElement('td'); td.textContent = row[k]; tr.appendChild(td) });
            tbody.appendChild(tr);
        });
        tbl.appendChild(tbody);
        previewArea.innerHTML = ''; previewArea.appendChild(tbl);
    }

    async function onGenerate() {
        const table = tablesEl.value; if (!table) return alert('Selecione tabela');
        const cols = Array.from(colsEl.querySelectorAll('input[type=checkbox]:checked')).map(i => i.value);
        const fmt = document.getElementById('format').value || 'csv';
        const payload = { table: table, columns: cols.length ? cols : null, format: fmt };
        try {
            const headers = apiHeaders(); headers['Content-Type'] = 'application/json';
            const res = await fetch('/report/generate', { method: 'POST', headers, body: JSON.stringify(payload) });
            if (!res.ok) throw new Error('Falha: ' + res.status);
            const blob = await res.blob();
            const disp = res.headers.get('content-disposition') || '';
            let filename = 'report.' + (fmt === 'excel' ? 'xlsx' : 'csv');
            const m = /filename=([^;]+)/.exec(disp); if (m) filename = m[1].replace(/"/g, '');
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a'); a.href = url; a.download = filename; a.textContent = 'Clique para baixar: ' + filename;
            a.style.display = 'block';
            previewArea.innerHTML = ''; previewArea.appendChild(a);
        } catch (e) { previewArea.innerText = '' + e }
    }

});
