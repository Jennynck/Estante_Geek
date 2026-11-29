
<script>
  import { onMount } from 'svelte';
  import { page } from '$app/state';
  import { goto } from '$app/navigation';

  import {
    guardarToken,
    requisicao
  } from '$lib/api.js';

  const CHAVE_EMAIL_PENDENTE =
    'estante_geek_email_pendente';

  const DURACAO_AVISO = 4500;

  let email = $state('');
  let senha = $state('');

  let mostrarSenha = $state(false);
  let carregando = $state(false);

  let erro = $state('');
  let aviso = $state('');

  let cadastroRecente = $state(false);

  let emailInvalido = $state(false);
  let emailVerificado = $state(false);

  let temporizadorErro;
  let temporizadorAviso;

  // ======================================
  // VALIDAÇÃO VISUAL DO E-MAIL
  // ======================================

  function validarEmail(evento) {
    const campo = evento.currentTarget;

    if (campo.validity.valueMissing) {
      emailInvalido = false;
      return;
    }

    if (campo.validity.typeMismatch) {
      evento.preventDefault();

      emailVerificado = true;
      emailInvalido = true;
      return;
    }

    emailInvalido = false;
  }

  function aoDigitarEmail(evento) {
    if (!emailVerificado) return;

    const campo = evento.currentTarget;

    emailInvalido =
      campo.value.trim() !== '' &&
      campo.validity.typeMismatch;
  }

  function aoSairEmail(evento) {
    const campo = evento.currentTarget;

    if (!campo.value.trim()) {
      emailInvalido = false;
      return;
    }

    emailVerificado = true;
    emailInvalido = campo.validity.typeMismatch;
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
    clearTimeout(temporizadorAviso);

    aviso = '';
    erro = mensagem;

    temporizadorErro = setTimeout(() => {
      erro = '';
    }, DURACAO_AVISO);
  }

  function mostrarAviso(mensagem) {
    clearTimeout(temporizadorErro);
    clearTimeout(temporizadorAviso);

    erro = '';
    aviso = mensagem;

    temporizadorAviso = setTimeout(() => {
      aviso = '';
    }, DURACAO_AVISO);
  }

  function limparMensagens() {
    clearTimeout(temporizadorErro);
    clearTimeout(temporizadorAviso);

    erro = '';
    aviso = '';
  }

  // ======================================
  // IDENTIFICAR CREDENCIAIS INCORRETAS
  // ======================================

  function credenciaisIncorretas(mensagem) {
    const texto = String(mensagem || '')
      .toLowerCase()
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '');

    return (
      texto.includes('e-mail ou senha incorretos') ||
      texto.includes('email ou senha incorretos') ||
      texto.includes('credenciais invalidas') ||
      texto.includes('invalid credentials') ||
      texto.includes('incorrect email or password')
    );
  }

  // ======================================
  // INICIALIZAÇÃO
  // ======================================

  onMount(() => {
    const veioDoCadastro =
      page.url.searchParams.get('cadastro') === 'ok';

    if (veioDoCadastro) {
      cadastroRecente = true;

      try {
        const emailGuardado = sessionStorage.getItem(
          CHAVE_EMAIL_PENDENTE
        );

        if (emailGuardado) {
          email = emailGuardado;

          sessionStorage.removeItem(
            CHAVE_EMAIL_PENDENTE
          );
        }
      } catch {
        // Preenchimento automático opcional.
      }

      mostrarAviso(
        'Cadastro realizado! Confira seu e-mail e confirme sua conta para fazer login.'
      );
    }

    return () => {
      clearTimeout(temporizadorErro);
      clearTimeout(temporizadorAviso);
    };
  });

  // ======================================
  // REALIZAR LOGIN
  // ======================================

  async function entrar(evento) {
    evento.preventDefault();

    if (carregando) return;

    limparMensagens();
    cadastroRecente = false;
    emailInvalido = false;

    if (senha.length < 8) {
      mostrarErro(
        'A senha deve conter no mínimo 8 caracteres.'
      );
      return;
    }

    carregando = true;

    try {
      const resposta = await requisicao(
        '/auth/login',
        {
          metodo: 'POST',
          autenticar: false,
          dados: {
            email: email.trim(),
            senha
          }
        }
      );

      if (!resposta?.access_token) {
        throw new Error(
          'Não foi possível iniciar a sessão.'
        );
      }

      guardarToken(resposta.access_token);

      // Leitor: Minha Estante
      // Administrador: Painel ADM

      let destino = '/minha-estante';

      try {
        const usuario = await requisicao(
          '/usuarios/me'
        );

        if (usuario?.is_admin === true) {
          destino = '/admin';
        }
      } catch {
        // As permissões continuam sendo
        // verificadas nas demais páginas
        // e pelo backend.
      }

      await goto(destino, {
        replaceState: true
      });

    } catch (falha) {
      const mensagem =
        falha?.message ||
        'Não foi possível entrar na sua conta.';

      const texto = mensagem.toLowerCase();

      // CONTA BLOQUEADA

      if (texto.includes('bloquead')) {
        mostrarErro(
          'Sua conta foi bloqueada por infringir as regras da plataforma.'
        );

      // E-MAIL OU SENHA INCORRETOS

      } else if (
        credenciaisIncorretas(mensagem)
      ) {
        mostrarErro(
          'E-mail ou senha incorretos. Se você ainda não possui uma conta, realize seu cadastro para acessar o Estante Geek.'
        );

      // OUTROS ERROS

      } else {
        mostrarErro(mensagem);
      }

    } finally {
      carregando = false;
    }
  }
</script>

<main class="pagina-autenticacao login">

  <!-- LOGO -->

  <a
    class="marca marca-grande"
    href="/catalogo"
  >
    <span>ESTANTE</span> GEEK
  </a>

  <div class="baloon">
    Faça login para acessar o seu acervo!
  </div>

  <!-- CARD DE LOGIN -->

  <section class="painel-autenticacao">
    <div class="painel-autenticacao__conteudo">

      <h1>
        Acesse sua conta na Estante Geek
      </h1>

      <p class="descricao-autenticacao">
        Bem-vindo de volta, colecionador!
      </p>

      <!-- AVISO DE CADASTRO RECENTE -->

      {#if cadastroRecente && aviso}
        <p
          class="mensagem sucesso"
          role="status"
        >
          {aviso}
        </p>
      {/if}

      <form onsubmit={entrar}>

        <!-- E-MAIL -->

        <label for="login-email">
          E-MAIL
        </label>

        <input
          id="login-email"
          class:email-invalido={emailInvalido}
          aria-invalid={emailInvalido}
          type="email"
          bind:value={email}
          placeholder="seu@email.com"
          autocomplete="email"
          required
          oninvalid={validarEmail}
          oninput={aoDigitarEmail}
          onblur={aoSairEmail}
        />

        <!-- SENHA -->

        <label for="login-senha">
          SENHA
        </label>

        <div class="campo-com-icone">
          <input
            id="login-senha"
            type={mostrarSenha
              ? 'text'
              : 'password'}
            bind:value={senha}
            placeholder="Digite sua senha"
            autocomplete="current-password"
            minlength="8"
            required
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

        <!-- ESQUECEU A SENHA -->

        <div class="ajuda-login">
          <a href="/esqueci-senha">
            Esqueceu a senha?
          </a>
        </div>

        <!-- ERROS TEMPORÁRIOS -->

        {#if erro}
          <p
            class="mensagem erro"
            role="alert"
          >
            {erro}
          </p>
        {/if}

        <!-- AVISOS DE SUCESSO -->

        {#if aviso && !cadastroRecente}
          <p
            class="mensagem sucesso"
            role="status"
          >
            {aviso}
          </p>
        {/if}

        <!-- BOTÃO ENTRAR -->

        <button
          type="submit"
          disabled={carregando}
          class="botao rosa principal largura-total"
        >
          ✦ {carregando
            ? 'ENTRANDO...'
            : 'ENTRAR'} ✦
        </button>

        <p class="observacao-login">
          Acesse sua estante e continue
          de onde parou
        </p>

      </form>
    </div>

    <!-- RODAPÉ -->

    <div class="painel-autenticacao__rodape">
      Ainda não tem conta?

      <a
        href="/cadastro"
        class="texto-azul"
      >
        CADASTRE-SE
      </a>
    </div>

  </section>

  <p class="rodape-logo">
    ★ ESTANTE GEEK ★
  </p>
</main>

<style>
  /* E-MAIL EM FORMATO INVÁLIDO */

  #login-email.email-invalido {
    border: 2px solid #ff416b;
    background: #fff1f4;
    box-shadow: 0 0 0 2px rgba(255, 65, 107, 0.12);
  }

  #login-email.email-invalido:focus {
    border-color: #ff416b;
    outline-color: #ff416b;
  }
</style>
