
<script>
  import '../app.css';
  import '$lib/comunidade.css';

  import { afterNavigate, goto } from '$app/navigation';
  import { obterToken, requisicao } from '$lib/api.js';

  let { children } = $props();

  let ultimaVerificacao = 0;

  function rotaPermitidaParaAdmin(caminho) {
    return (
      caminho === '/admin' ||
      caminho.startsWith('/admin/') ||
      caminho === '/minha-conta' ||
      caminho.startsWith('/minha-conta/')
    );
  }

  afterNavigate(() => {
    const verificacaoAtual = ++ultimaVerificacao;

    async function verificarAcesso() {
      const token = obterToken();

      if (!token) return;

      const caminho = window.location.pathname;

      // O admin pode acessar o painel e o próprio perfil.
      if (rotaPermitidaParaAdmin(caminho)) {
        return;
      }

      try {
        const usuario = await requisicao('/usuarios/me');

        if (verificacaoAtual !== ultimaVerificacao) {
          return;
        }

        if (
          usuario.is_admin === true &&
          !rotaPermitidaParaAdmin(window.location.pathname)
        ) {
          await goto('/admin', {
            replaceState: true
          });
        }
      } catch {
        // O api.js trata os erros de autenticação.
      }
    }

    void verificarAcesso();
  });
</script>

{@render children()}
