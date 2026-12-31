/* Confirmação de presença: botão "Confirmar presença" → janela com "Nome completo" → Confirmar.
   Para onde vai (config.js → confirmacao):
   - endereco: URL que recebe POST com JSON { nome, enviadoEm } e guarda na lista (site em endereço próprio).
   - porWhatsapp: true → abre o WhatsApp de casal.whatsapp.numero com a mensagem pronta.
   - nenhum dos dois: a janela funciona, mas avisa que as confirmações ainda não estão sendo recebidas
     (nunca diz "confirmado" sem ter enviado de verdade).
   Quem confirmou neste aparelho vê "Presença confirmada" no botão (guardado só no aparelho). */
(function () {
  'use strict';
  const C = window.CONVITE || {};
  const cf = C.confirmacao || {};
  const wz = C.whatsapp || {};
  const numero = String(wz.numero || '').replace(/\D/g, '');
  const destino = cf.endereco ? 'lista' : (cf.porWhatsapp && numero ? 'whatsapp' : '');
  const guardar = (v) => { try { localStorage.setItem('kb-confirmado', v); } catch (e) { /* sem storage */ } };
  const lido = () => { try { return localStorage.getItem('kb-confirmado') || ''; } catch (e) { return ''; } };

  let janela, campo, aviso, botaoEnviar, linkWhats, ultimoFoco = null;

  function montarJanela() {
    janela = document.createElement('div');
    janela.className = 'confirmar-fundo';
    janela.hidden = true;
    janela.innerHTML = `
<div class="confirmar-cartao papel" role="dialog" aria-modal="true" aria-labelledby="confirmar-titulo">
  <button type="button" class="confirmar-fechar" aria-label="Fechar">×</button>
  <h2 id="confirmar-titulo" class="confirmar-titulo">Confirmar presença</h2>
  <span class="fio" aria-hidden="true"></span>
  <form class="confirmar-form" novalidate>
    <label for="confirmar-nome">Nome completo</label>
    <input id="confirmar-nome" name="nome" type="text" autocomplete="name" autocapitalize="words" maxlength="120" required>
    <p class="confirmar-aviso" aria-live="polite"></p>
    <button type="submit" class="confirmar-enviar">Confirmar</button>
    <a class="confirmar-whats" hidden target="_blank" rel="noopener">Enviar pelo WhatsApp</a>
  </form>
</div>`;
    document.body.appendChild(janela);
    campo = janela.querySelector('input');
    aviso = janela.querySelector('.confirmar-aviso');
    botaoEnviar = janela.querySelector('.confirmar-enviar');
    linkWhats = janela.querySelector('.confirmar-whats');
    janela.querySelector('.confirmar-fechar').addEventListener('click', fechar);
    janela.addEventListener('click', (ev) => { if (ev.target === janela) fechar(); });
    document.addEventListener('keydown', (ev) => { if (!janela.hidden && ev.key === 'Escape') fechar(); });
    janela.querySelector('form').addEventListener('submit', enviar);
  }

  function abrir() {
    if (!janela) montarJanela();
    ultimoFoco = document.activeElement;
    aviso.textContent = ''; aviso.className = 'confirmar-aviso';
    linkWhats.hidden = true; botaoEnviar.hidden = false; botaoEnviar.disabled = false;
    campo.value = lido();
    janela.hidden = false;
    document.documentElement.classList.add('confirmando');
    requestAnimationFrame(() => { janela.classList.add('aberta'); campo.focus({ preventScroll: true }); });
  }
  function fechar() {
    if (!janela || janela.hidden) return;
    janela.classList.remove('aberta');
    document.documentElement.classList.remove('confirmando');
    setTimeout(() => { janela.hidden = true; }, 250);
    if (ultimoFoco && ultimoFoco.focus) ultimoFoco.focus({ preventScroll: true });
  }

  function dizer(texto, tipo) { aviso.textContent = texto; aviso.className = 'confirmar-aviso' + (tipo ? ' ' + tipo : ''); }
  function marcarConfirmado(nome) {
    guardar(nome);
    document.querySelectorAll('.bt-confirmar').forEach(desenharBotao);
  }

  async function enviar(ev) {
    ev.preventDefault();
    const nome = campo.value.replace(/\s+/g, ' ').trim();
    if (nome.split(' ').filter((p) => p.length > 1).length < 2) {
      dizer('Escreva o nome completo, com sobrenome.', 'erro'); campo.focus(); return;
    }
    const primeiro = nome.split(' ')[0];
    if (destino === 'lista') {
      botaoEnviar.disabled = true; dizer('Enviando…');
      try {
        const r = await fetch(cf.endereco, {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ nome, enviadoEm: new Date().toISOString() })
        });
        if (!r.ok) throw new Error('HTTP ' + r.status);
        marcarConfirmado(nome);
        botaoEnviar.hidden = true;
        dizer(`Presença confirmada! Obrigada, ${primeiro}. Esperamos você.`, 'ok');
      } catch (e) {
        botaoEnviar.disabled = false;
        dizer('Não conseguimos enviar agora. Verifique a internet e tente de novo.', 'erro');
      }
      return;
    }
    if (destino === 'whatsapp') {
      const msg = (cf.mensagem || 'Confirmo minha presença: {nome}').replace('{nome}', nome);
      linkWhats.href = `https://wa.me/${numero}?text=${encodeURIComponent(msg)}`;
      linkWhats.hidden = false; botaoEnviar.hidden = true;
      dizer('Toque abaixo para enviar a confirmação pelo WhatsApp.', '');
      linkWhats.onclick = () => { marcarConfirmado(nome); setTimeout(fechar, 400); };
      return;
    }
    dizer('As confirmações ainda não estão sendo recebidas por aqui. Tente de novo em breve.', 'erro');
  }

  function desenharBotao(b) {
    const nome = lido();
    b.classList.toggle('feito', !!nome);
    b.textContent = nome ? 'Presença confirmada' : (cf.rotulo || 'Confirmar presença');
    b.setAttribute('aria-label', nome ? `Presença confirmada para ${nome}. Tocar para alterar` : (cf.rotulo || 'Confirmar presença'));
  }

  /* o botão nasce com as cenas (cenas.js); liga aqui quando aparecer */
  function ligar() {
    document.querySelectorAll('.bt-confirmar:not([data-ligado])').forEach((b) => {
      b.dataset.ligado = '1';
      desenharBotao(b);
      b.addEventListener('click', abrir);
    });
  }
  new MutationObserver(ligar).observe(document.documentElement, { childList: true, subtree: true });
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ligar); else ligar();

  window.Confirmar = { abrir, fechar, destino };
})();
