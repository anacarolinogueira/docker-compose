const form = document.querySelector("#formulario");
const lista = document.querySelector("#lista");
const mensagem = document.querySelector("#mensagem");
const nome = document.querySelector("#nome");
const preco = document.querySelector("#preco");
async function listar() {
 const resposta = await fetch("/api/produtos");
 if (!resposta.ok) throw new Error("Falha ao listar produtos.");
 const produtos = await resposta.json();
 lista.replaceChildren();
 for (const produto of produtos) {
 const item = document.createElement("li");
 const valor = Number(produto.preco).toFixed(2);
 item.textContent = `${produto.nome} - R$ ${valor}`;
 lista.appendChild(item);
 }
}
form.addEventListener("submit", async (evento) => {
 evento.preventDefault();
 try {
 const resposta = await fetch("/api/produtos", {
 method: "POST",
 headers: { "Content-Type": "application/json" },
 body: JSON.stringify({ nome: nome.value, preco: preco.value })
 });
 if (!resposta.ok) {
 const erro = await resposta.json();
 throw new Error(erro.erro || "Falha no cadastro.");
 }
 form.reset();
 await listar();
 mensagem.textContent = "Produto cadastrado!";
 } catch (erro) { mensagem.textContent = erro.message; }
});
async function atualizar() {
 try {
 await listar();
 mensagem.textContent = "Lista atualizada.";
 } catch (erro) { mensagem.textContent = erro.message; }
}
document.querySelector("#atualizar").onclick = atualizar;
atualizar();
