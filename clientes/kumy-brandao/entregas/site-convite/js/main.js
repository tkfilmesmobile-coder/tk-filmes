/* Orquestra os estados do convite (relatório v1.1, seção 08):
   carregando → fechado → desatando → abrindo → revelando → ativo.
   Qualquer falha visual libera o convite em vez de travar a pessoa na porta. */
(function () {
  'use strict';

  const html = document.documentElement;
  const reduz = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const ler = (k) => { try { return sessionStorage.getItem(k); } catch (e) { return null; } };
  const gravar = (k, v) => { try { sessionStorage.setItem(k, v); } catch (e) { /* sem storage */ } };

  function semAnimacao() {
    html.className = 'sem-anim';
    try { window.Orn.aplicar(); window.Cenas.montar(true); } catch (e) { /* conteúdo fica como está */ }
  }

  function iniciar() {
    html.dataset.estado = 'carregando';
    if (!window.gsap || !window.ScrollTrigger || !window.CONVITE || !window.Orn) return semAnimacao();
    try {
      gsap.registerPlugin(ScrollTrigger);
      ScrollTrigger.config({ ignoreMobileResize: true });
      if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
      window.Orn.aplicar();
      window.Cenas.montar(false);

      /* Voltando da lista de presentes (marca feita ao tocar no botão da lista): direto ao convite,
         no mesmo ponto. A marca vale uma vez só; recarregar ou abrir o link de novo mostra a introdução. */
      const voltando = ler('kb-volta') === '1';
      try { sessionStorage.removeItem('kb-volta'); } catch (e) { /* sem storage */ }
      if (voltando) {
        window.Envelope.descartar();
        window.Cenas.ativar({ posicao: +ler('kb-pos') || 0 });
        return;
      }

      window.Envelope.montar();
      const abrir = () => window.Envelope.abrir(reduz, () => {
        gravar('kb-aberto', '1');
        window.Cenas.ativar({});
      });

      /* Envelope fechado: só abre com um toque NOVO (o toque que pulou a introdução não conta) */
      let tocouEm = 0, prontoEm = Infinity;
      window.addEventListener('pointerdown', () => { tocouEm = performance.now(); }, { capture: true, passive: true });
      const botao = document.getElementById('abrir');
      function aoClicar(ev) {
        const peloTeclado = ev.detail === 0;
        if (!peloTeclado && tocouEm < prontoEm) return;
        botao.removeEventListener('click', aoClicar);
        abrir();
      }
      function fechado() {
        html.classList.remove('na-intro');
        html.dataset.estado = 'fechado';
        prontoEm = performance.now();
        botao.addEventListener('click', aoClicar);
        document.getElementById('pular').addEventListener('click', (ev) => {
          if (ev.detail !== 0 && tocouEm < prontoEm) return;
          window.Envelope.pular(abrir);
        });
      }

      /* Introdução (vídeo do casal) antes do envelope. Toca também com "Reduzir movimento" ligado
         (comum no iPhone): é o conteúdo da abertura, e quem quiser pula com um toque. */
      html.classList.add('na-intro');
      html.dataset.estado = 'introducao';
      window.Envelope.introducao(fechado);
    } catch (erro) {
      console.error('Convite: animação desligada por erro', erro);
      try { window.Envelope.descartar(); window.Cenas.ativar({}); } catch (e) { semAnimacao(); }
    }
  }

  iniciar();
})();
