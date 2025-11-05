// --- IMPORTANTE ---
// Esta URL aponta para o servidor local.
// Para produção, mude para a URL do seu servidor no Render.com.
const URL_API = 'http://127.0.0.1:5000/api';
// ------------------

document.addEventListener('DOMContentLoaded', iniciarApp);

function qs(sel){return document.querySelector(sel)}
function ce(tag){return document.createElement(tag)}

async function iniciarApp(){
	anexarManipuladoresFormulario();
	await carregarDadosIniciais();
}

async function carregarDadosIniciais(){
	try{
	const res = await fetch(`${URL_API}/dados-iniciais`);
		if(!res.ok) throw new Error('Falha ao carregar dados');
		const dados = await res.json();
		popularListaTutores(dados.tutores);
		popularListaPets(dados.pets);
		popularListaConsultas(dados.consultas);
		popularSelectTutores(dados.tutores);
		popularSelectPets(dados.pets);
	}catch(err){
		console.error(err);
		alert('Não foi possível carregar os dados. Verifique o backend.');
	}
}

function anexarManipuladoresFormulario(){
	qs('#form-tutor').addEventListener('submit', async e=>{
		e.preventDefault();
		const form = e.target;
	const data = {nome: form.nome.value.trim(), telefone: form.telefone.value.trim()};
	await postarDados('tutores', data);
		form.reset();
		await carregarDadosIniciais();
	});

	qs('#form-pet').addEventListener('submit', async e=>{
		e.preventDefault();
		const form = e.target;
	const data = {nome: form.nome.value.trim(), especie: form.especie.value.trim(), raca: form.raca.value.trim(), tutor_id: Number(form.tutor_id.value)};
	await postarDados('pets', data);
		form.reset();
		await carregarDadosIniciais();
	});

	qs('#form-consulta').addEventListener('submit', async e=>{
		e.preventDefault();
		const form = e.target;
		// transformar datetime-local para ISO
		const dh = form.data_hora.value;
		const iso = dh ? new Date(dh).toISOString() : null;
	const data = {data_hora: iso, veterinario: form.veterinario.value.trim(), descricao: form.descricao.value.trim(), pet_id: Number(form.pet_id.value)};
	await postarDados('consultas', data);
		form.reset();
		await carregarDadosIniciais();
	});

	// delegação para exclusão nas tabelas
	qs('#lista-tutores tbody').addEventListener('click', async e=>{
		const btn = e.target.closest('.btn-excluir');
		if(!btn) return;
		const id = btn.dataset.id;
		if(confirm('Confirma exclusão do tutor?')){
			await excluirItem('tutores', id);
			await carregarDadosIniciais();
		}
	});

	qs('#lista-pets tbody').addEventListener('click', async e=>{
		const btn = e.target.closest('.btn-excluir');
		if(!btn) return;
		const id = btn.dataset.id;
		if(confirm('Confirma exclusão do pet?')){
			await excluirItem('pets', id);
			await carregarDadosIniciais();
		}
	});

	qs('#lista-consultas tbody').addEventListener('click', async e=>{
		const btn = e.target.closest('.btn-excluir');
		if(!btn) return;
		const id = btn.dataset.id;
		if(confirm('Confirma exclusão da consulta?')){
			await excluirItem('consultas', id);
			await carregarDadosIniciais();
		}
	});
}

async function postarDados(tipo, data){
	try{
		const res = await fetch(`${URL_API}/${tipo}`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
		if(!res.ok){
			const err = await res.json().catch(()=>({error: 'erro'}));
			alert('Erro: '+(err.error||res.statusText));
			return null;
		}
		return await res.json();
	}catch(err){console.error(err);alert('Erro ao postar dados');}
}

async function excluirItem(tipo, id){
	try{
	const res = await fetch(`${URL_API}/${tipo}/${id}`,{method:'DELETE'});
		if(!res.ok) throw new Error('Falha ao excluir');
		return true;
	}catch(err){console.error(err);alert('Erro ao excluir');return false}
}

function popularListaTutores(tutores){
	const tbody = qs('#lista-tutores tbody'); tbody.innerHTML = '';
	tutores.forEach(t=>{
		const tr = ce('tr');
		tr.innerHTML = `<td>${t.id}</td><td>${t.nome}</td><td>${t.telefone}</td><td><button class="btn-excluir" data-id="${t.id}">Excluir</button></td>`;
		tbody.appendChild(tr);
	});
}

function popularListaPets(pets){
	const tbody = qs('#lista-pets tbody'); tbody.innerHTML = '';
	pets.forEach(p=>{
		const tr = ce('tr');
		tr.innerHTML = `<td>${p.id}</td><td>${p.nome}</td><td>${p.especie}</td><td>${p.raca||''}</td><td>${p.tutor_id}</td><td><button class="btn-excluir" data-id="${p.id}">Excluir</button></td>`;
		tbody.appendChild(tr);
	});
}

function popularListaConsultas(consultas){
	const tbody = qs('#lista-consultas tbody'); tbody.innerHTML = '';
	consultas.forEach(c=>{
		const tr = ce('tr');
		const dh = c.data_hora ? new Date(c.data_hora).toLocaleString() : '';
		tr.innerHTML = `<td>${c.id}</td><td>${dh}</td><td>${c.veterinario}</td><td>${c.pet_id}</td><td>${c.descricao||''}</td><td><button class="btn-excluir" data-id="${c.id}">Excluir</button></td>`;
		tbody.appendChild(tr);
	});
}

function popularSelectTutores(tutores){
	const sel = qs('#select-tutor-pet'); sel.innerHTML = '<option value="">-- selecione --</option>';
	tutores.forEach(t=>{
		const opt = ce('option'); opt.value = t.id; opt.textContent = `${t.nome} (${t.telefone})`; sel.appendChild(opt);
	});
}

function popularSelectPets(pets){
	const sel = qs('#select-pet-consulta'); sel.innerHTML = '<option value="">-- selecione --</option>';
	pets.forEach(p=>{
		const opt = ce('option'); opt.value = p.id; opt.textContent = `${p.nome} — ${p.especie}`; sel.appendChild(opt);
	});
}

