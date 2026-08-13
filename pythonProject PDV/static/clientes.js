// ================= ELEMENTOS =================
const cpf = document.getElementById("cpf");
const rg = document.getElementById("rg");
const telefone = document.getElementById("telefone");
const cep = document.getElementById("cep");

const endereco = document.getElementById("endereco");
const bairro = document.getElementById("bairro");
const cidade = document.getElementById("cidade");
const estado = document.getElementById("estado");

// ================= MÁSCARAS =================
function mascaraCPF(v){
return v.replace(/\D/g,'')
.replace(/(\d{3})(\d)/,'$1.$2')
.replace(/(\d{3})(\d)/,'$1.$2')
.replace(/(\d{3})(\d{1,2})$/,'$1-$2');
}

function mascaraRG(v){
return v.replace(/\D/g,'')
.replace(/(\d{2})(\d)/,'$1.$2')
.replace(/(\d{3})(\d)/,'$1.$2')
.replace(/(\d{3})(\d{1})$/,'$1-$2');
}

function mascaraTelefone(v){
return v.replace(/\D/g,'')
.replace(/(\d{2})(\d)/,'($1) $2')
.replace(/(\d{5})(\d)/,'$1-$2');
}

function mascaraCEP(v){
return v.replace(/\D/g,'')
.replace(/(\d{5})(\d)/,'$1-$2');
}

// ================= EVENTOS =================
if (cpf){
cpf.addEventListener("input", () => {
cpf.value = mascaraCPF(cpf.value);
});
}

if (rg){
rg.addEventListener("input", () => {
rg.value = mascaraRG(rg.value);
});
}

if (telefone){
telefone.addEventListener("input", () => {
telefone.value = mascaraTelefone(telefone.value);
});
}

if (cep){
cep.addEventListener("input", () => {
cep.value = mascaraCEP(cep.value);
});

```
cep.addEventListener("blur", () => {

    let cepLimpo = cep.value.replace(/\D/g, '');

    if (cepLimpo.length !== 8) return;

    fetch(`https://viacep.com.br/ws/${cepLimpo}/json/`)
    .then(res => res.json())
    .then(dados => {

        if (dados.erro){
            alert("CEP não encontrado");
            return;
        }

        if (endereco) endereco.value = dados.logradouro || '';
        if (bairro) bairro.value = dados.bairro || '';
        if (cidade) cidade.value = dados.localidade || '';
        if (estado) estado.value = dados.uf || '';

    })
    .catch(() => alert("Erro ao buscar CEP"));
});
```

}

// ================= BUSCA CLIENTE (OPCIONAL) =================
function buscarCliente(){
const busca = document.getElementById("busca");
const resultado = document.getElementById("resultado");

```
if (!busca || !resultado) return;

const termo = busca.value.trim();
if (!termo) return;

fetch(`/clientes/buscar?q=${encodeURIComponent(termo)}`)
.then(r => r.json())
.then(dados => {

    resultado.innerHTML = "";

    dados.forEach(c => {
        resultado.innerHTML += `
            <tr>
                <td>${c.nome}</td>
                <td>${c.cpf}</td>
            </tr>
        `;
    });

})
.catch(() => alert("Erro na busca"));
```

}




