
<script>
  import { onMount } from 'svelte';
  import { page } from '$app/state';
  import { goto } from '$app/navigation';
  import { requisicao } from '$lib/api.js';

  let carregando = $state(true);
  let erro = $state('');
  let sucesso = $state('');

  onMount(() => {
    let ativo = true;
    let temporizador;

    async function confirmarEmail() {
      const token = page.url.searchParams.get('token');

      if (!token) {
        erro = 'Link de confirmação inválido.';
        carregando = false;
        return;
      }

      try {
        const resposta = await requisicao(
          '/auth/confirmar-email',
          {
            metodo: 'POST',
            autenticar: false,
            dados: { token }
          }
        );

        if (!ativo) return;

        sucesso =
          resposta?.mensagem ||
          'Seu e-mail foi confirmado com sucesso!';

        // Após confirmar, retorna automaticamente
        // para a tela de Login.
        temporizador = setTimeout(() => {
          if (ativo) {
            void goto('/login', {
              replaceState: true
            });
          }
        }, 1800);

      } catch (falha) {
        if (!ativo) return;

        erro =
          falha?.message ||
          'Não foi possível confirmar seu e-mail.';

      } finally {
        if (ativo) {
          carregando = false;
        }
      }
    }

    void confirmarEmail();

    return () => {
      ativo = false;
      clearTimeout(temporizador);
    };
  });
</script>

<main class="pagina-autenticacao">
  <a
    class="marca marca-grande"
    href="/catalogo"
  >
    <span>ESTANTE</span> GEEK
  </a>

  <section class="painel-autenticacao">
    <div class="painel-autenticacao__conteudo">

      <h1>Confirmação de e-mail</h1>

      {#if carregando}
        <p
          class="descricao-autenticacao"
          role="status"
        >
          Confirmando seu e-mail...
        </p>

      {:else if sucesso}
        <div class="confirmacao-sucesso">
          <span
            class="icone-sucesso"
            aria-hidden="true"
          >
            ✓
          </span>

          <h2>E-MAIL CONFIRMADO!</h2>

          <p class="mensagem sucesso" role="status">
            {sucesso}
          </p>

          <p class="descricao-autenticacao">
            Redirecionando para o Login...
          </p>
        </div>

      {:else}
        <p
          class="mensagem erro"
          role="alert"
        >
          {erro}
        </p>

        <p class="descricao-autenticacao">
          Não foi possível concluir a confirmação.
          Verifique se o link está correto.
        </p>

        <a
          class="botao azul largura-total"
          href="/login"
        >
          VOLTAR AO LOGIN
        </a>
      {/if}

    </div>
  </section>
</main>

<style>
  .confirmacao-sucesso {
    text-align: center;
    padding: 12px 0;
  }

  .icone-sucesso {
    display: grid;
    place-items: center;

    width: 70px;
    height: 70px;

    margin: 0 auto 18px;

    background: #b3edc8;
    color: #225b39;

    border: 3px solid #292033;
    border-radius: 50%;

    box-shadow: 4px 4px 0 #292033;

    font-size: 38px;
    font-weight: bold;
  }

  .confirmacao-sucesso h2 {
    color: #823cf2;

    font: 32px/1.2 'Bangers',
      Impact, sans-serif;

    margin: 0 0 18px;
  }

  .confirmacao-sucesso .mensagem {
    margin-bottom: 15px;
  }

  .confirmacao-sucesso .descricao-autenticacao {
    margin: 12px 0 0;
    font-size: 13px;
    text-align: center;
  }
</style>
