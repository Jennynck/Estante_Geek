
<script>
  import { onMount } from 'svelte';
  import { requisicao } from '$lib/api.js';

  const CHAVE_EMAIL_PENDENTE =
    'estante_geek_email_pendente';

  const DURACAO_AVISO = 4500;

  let nome_usuario = $state('');
  let nome_perfil = $state('');
  let email = $state('');
  let senha = $state('');
  let confirmar = $state('');

  let instagram = $state('');
  let discord = $state('');
  let x = $state('');

  let mostrarSenha = $state(false);
  let mostrarConfirmacao = $state(false);
  let mostrarContatos = $state(false);

  let carregando = $state(false);
  let erro = $state('');
  let sucesso = $state('');

  let cadastroConcluido = $state(false);

  let temporizadorErro;
  let temporizadorSucesso;

  // ======================================
  // VALIDAÇÃO DO E-MAIL DO CADASTRO
  // ======================================

  function validarEmail(evento) {
    const campo = evento.currentTarget;

    if (campo.validity.valueMissing) {
      campo.setCustomValidity('');
      return;
    }

    if (campo.validity.typeMismatch) {
      campo.setCustomValidity(
        'O formato do e-mail não está correto.'
      );
      return;
    }

    campo.setCustomValidity('');
  }

  function limparValidacaoEmail(evento) {
    evento.currentTarget.setCustomValidity('');
  }

  // ======================================
  // VALIDAÇÃO DA SENHA
  // ======================================

  function validarSenha(evento) {
    const campo = evento.currentTarget;

    if (campo.validity.valueMissing) {
      campo.setCustomValidity('');
      return;
    }

    if (
      campo.validity.tooShort ||
      campo.value.length < 8
    ) {
      campo.setCustomValidity(
        'A senha deve conter no mínimo 8 caracteres.'
      );
      return;
    }

    campo.setCustomValidity('');
  }

  function limparValidacaoSenha(evento) {
    evento.currentTarget.setCustomValidity('');
  }

  // ======================================
  // MENSAGENS TEMPORÁRIAS
  // ======================================

  function mostrarErro(mensagem) {
    clearTimeout(temporizadorErro);
    clearTimeout(temporizadorSucesso);

    sucesso = '';
    erro = mensagem;

    temporizadorErro = setTimeout(() => {
      erro = '';
    }, DURACAO_AVISO);
  }

  function mostrarSucesso(mensagem) {
    clearTimeout(temporizadorErro);
    clearTimeout(temporizadorSucesso);

    erro = '';
    sucesso = mensagem;

    temporizadorSucesso = setTimeout(() => {
      sucesso = '';
    }, DURACAO_AVISO);
  }

  function limparMensagens() {
    clearTimeout(temporizadorErro);
    clearTimeout(temporizadorSucesso);

    erro = '';
    sucesso = '';
  }

  onMount(() => {
    return () => {
      clearTimeout(temporizadorErro);
      clearTimeout(temporizadorSucesso);
    };
  });

  // ======================================
  // CADASTRAR
  // ======================================

  async function cadastrar(evento) {
    evento.preventDefault();

    if (carregando || cadastroConcluido) return;

    limparMensagens();

    if (senha.length < 8) {
      mostrarErro(
        'A senha deve conter no mínimo 8 caracteres.'
      );
      return;
    }

    if (senha !== confirmar) {
      mostrarErro(
        'As senhas informadas não são iguais.'
      );
      return;
    }

    if (!nome_usuario.trim()) {
      mostrarErro('Digite seu nome.');
      return;
    }

    if (!nome_perfil.trim()) {
      mostrarErro('Digite seu nome de perfil.');
      return;
    }

    if (!email.trim()) {
      mostrarErro('Informe seu e-mail.');
      return;
    }

    carregando = true;

    try {
      await requisicao('/auth/cadastro', {
        metodo: 'POST',
        autenticar: false,
        dados: {
          nome_usuario: nome_usuario.trim(),
          nome_perfil: nome_perfil.trim(),
          email: email.trim(),
          senha,
          instagram: instagram.trim() || null,
          discord: discord.trim() || null,
          x: x.trim() || null
        }
      });

      try {
        sessionStorage.setItem(
          CHAVE_EMAIL_PENDENTE,
          email.trim()
        );
      } catch {
        // Preenchimento automático opcional.
      }

      cadastroConcluido = true;

      mostrarSucesso(
        'Seu cadastro foi realizado com sucesso!'
      );

    } catch (falha) {
      mostrarErro(
        falha?.message ||
        'Não foi possível criar a conta.'
      );
    } finally {
      carregando = false;
    }
  }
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

      {#if cadastroConcluido}
        <!--
          TELA DE CONFIRMAÇÃO

          Não exibe os títulos do
          formulário de cadastro.
        -->

        <div class="confirmacao-cadastro">
          <div
            class="icone-confirmacao"
            aria-hidden="true"
          >
            ✉
          </div>

          <p class="confirmacao-etapa">
            ✦ SÓ FALTA UM PASSO ✦
          </p>

          <h1 class="titulo-confirmacao">
            CADASTRO REALIZADO!
          </h1>

          <p class="confirmacao-descricao">
            Sua conta foi criada!
            Agora precisamos confirmar seu e-mail.
          </p>

          <!--
            ÚNICA ALTERAÇÃO DE TEXTO:

            Não mostra o endereço de e-mail
            informado pelo usuário.
          -->

          <div class="orientacao-email">
            <strong>
              VERIFIQUE SEU E-MAIL
            </strong>

            <p>
              Se o seu e-mail estiver cadastrado corretamente,
              enviaremos uma mensagem de confirmação para
              ativar sua conta.
            </p>

            <p>
              Acesse sua caixa de entrada e clique no link
              recebido para concluir a ativação.
            </p>

            <small>
              Não encontrou? Confira também
              sua pasta de spam.
            </small>
          </div>

          {#if sucesso}
            <p
              class="mensagem sucesso"
              role="status"
            >
              {sucesso}
            </p>
          {/if}

          <a
            class="botao rosa principal largura-total"
            href="/login?cadastro=ok"
          >
            ✦ IR PARA O LOGIN ✦
          </a>
        </div>

      {:else}
        <!-- FORMULÁRIO DE CADASTRO ORIGINAL -->

        <h1>
          Crie sua conta na Estante Geek
        </h1>

        <p class="descricao-autenticacao">
          Prepare sua estante e comece sua coleção!
        </p>

        <form onsubmit={cadastrar}>

          <label for="cadastro-nome">
            NOME
          </label>

          <input
            id="cadastro-nome"
            type="text"
            bind:value={nome_usuario}
            maxlength="50"
            required
            placeholder="Digite seu nome"
            autocomplete="name"
          />

          <label for="cadastro-perfil">
            NOME DE PERFIL
          </label>

          <input
            id="cadastro-perfil"
            type="text"
            bind:value={nome_perfil}
            maxlength="50"
            required
            placeholder="Como os colecionadores verão você"
          />

          <label for="cadastro-email">
            E-MAIL
          </label>

          <input
            id="cadastro-email"
            type="email"
            bind:value={email}
            maxlength="100"
            required
            placeholder="seu@email.com"
            autocomplete="email"
            oninvalid={validarEmail}
            oninput={limparValidacaoEmail}
          />

          <label for="cadastro-senha">
            SENHA
          </label>

          <div class="campo-com-icone">
            <input
              id="cadastro-senha"
              type={mostrarSenha
                ? 'text'
                : 'password'}
              bind:value={senha}
              minlength="8"
              maxlength="72"
              required
              placeholder="Digite sua senha"
              autocomplete="new-password"
              oninvalid={validarSenha}
              oninput={limparValidacaoSenha}
            />

            <button
              type="button"
              class="icone-senha"
              aria-label={mostrarSenha
                ? 'Ocultar senha'
                : 'Mostrar senha'}
              onclick={() =>
                mostrarSenha = !mostrarSenha
              }
            >
              {mostrarSenha ? '🙈' : '👁'}
            </button>
          </div>

          <label for="cadastro-confirmar">
            CONFIRMAR SENHA
          </label>

          <div class="campo-com-icone">
            <input
              id="cadastro-confirmar"
              type={mostrarConfirmacao
                ? 'text'
                : 'password'}
              bind:value={confirmar}
              required
              placeholder="Repita sua senha"
              autocomplete="new-password"
            />

            <button
              type="button"
              class="icone-senha"
              aria-label={mostrarConfirmacao
                ? 'Ocultar confirmação de senha'
                : 'Mostrar confirmação de senha'}
              onclick={() =>
                mostrarConfirmacao =
                  !mostrarConfirmacao
              }
            >
              {mostrarConfirmacao ? '🙈' : '👁'}
            </button>
          </div>

          <div class="divisor-legenda">
            CONTATOS EXTERNOS
          </div>

          <button
            type="button"
            class="botao-contatos"
            aria-expanded={mostrarContatos}
            onclick={() =>
              mostrarContatos = !mostrarContatos
            }
          >
            {mostrarContatos
              ? '− Ocultar contatos opcionais'
              : '+ Adicionar rede social ou contato'}
          </button>

          {#if mostrarContatos}
            <div class="contatos-opcionais">

              <label for="instagram">
                INSTAGRAM
              </label>

              <input
                id="instagram"
                type="text"
                bind:value={instagram}
                placeholder="@seu_usuario"
                maxlength="50"
              />

              <label for="discord">
                DISCORD
              </label>

              <input
                id="discord"
                type="text"
                bind:value={discord}
                placeholder="Seu usuário"
                maxlength="50"
              />

              <label for="x">
                X (TWITTER)
              </label>

              <input
                id="x"
                type="text"
                bind:value={x}
                placeholder="@seu_usuario"
                maxlength="50"
              />
            </div>
          {/if}

          {#if erro}
            <p
              class="mensagem erro"
              role="alert"
            >
              {erro}
            </p>
          {/if}

          <button
            type="submit"
            disabled={carregando}
            class="botao rosa principal largura-total"
          >
            ✦ {carregando
              ? 'CADASTRANDO...'
              : 'CADASTRAR'} ✦
          </button>
        </form>
      {/if}
    </div>

    <!--
      No cadastro concluído, retiramos
      o link de login duplicado.
    -->

    {#if !cadastroConcluido}
      <div class="painel-autenticacao__rodape">
        Já tem uma conta?

        <a
          href="/login"
          class="texto-azul"
        >
          FAÇA LOGIN
        </a>
      </div>
    {/if}
  </section>

  <p class="rodape-logo">
    ★ ESTANTE GEEK ★
  </p>
</main>

<style>
  .confirmacao-cadastro {
    padding: 14px 0 8px;
    text-align: center;
  }

  .icone-confirmacao {
    display: grid;
    place-items: center;
    width: 76px;
    height: 76px;
    margin: 0 auto 17px;
    border: 3px solid #292033;
    border-radius: 50%;
    background: #dfcbff;
    color: #823cf2;
    font-size: 39px;
    box-shadow: 4px 5px #292033;
  }

  .confirmacao-etapa {
    margin: 0 0 9px;
    color: #ff416b;
    font: 18px 'Bangers', Impact, sans-serif;
    letter-spacing: 1px;
  }

  .confirmacao-cadastro .titulo-confirmacao {
    margin: 0 0 14px;
    color: #823cf2;
    font: 40px/1.15 'Bangers', Impact, sans-serif;
    text-shadow: 3px 3px #e0d0f0;
  }

  .confirmacao-descricao {
    margin: 0 0 25px;
    color: #66556f;
    font-size: 15px;
    line-height: 1.6;
  }

  .orientacao-email {
    margin-bottom: 25px;
    padding: 20px 17px;
    background: #f5edff;
    border: 2px solid #d8c2f5;
    border-radius: 11px;
    text-align: center;
  }

  .orientacao-email strong {
    display: block;
    color: #823cf2;
    font: 24px 'Bangers', Impact, sans-serif;
    margin-bottom: 12px;
  }

  .orientacao-email p {
    margin: 10px 0;
    color: #66556f;
    font-size: 13px;
    line-height: 1.6;
  }

  .orientacao-email small {
    display: block;
    margin-top: 12px;
    color: #9684a1;
    font-size: 12px;
  }

  .confirmacao-cadastro .mensagem {
    margin-bottom: 21px;
  }

  .confirmacao-cadastro .principal {
    display: flex;
    align-items: center;
    justify-content: center;
    text-decoration: none;
  }

  @media (max-width: 480px) {
    .confirmacao-cadastro .titulo-confirmacao {
      font-size: 34px;
    }

    .orientacao-email {
      padding: 15px 12px;
    }
  }
</style>
