"use client";

type AuthPanelProps = {
  username: string;
  password: string;
  authMessage: string;
  onUsernameChange: (value: string) => void;
  onPasswordChange: (value: string) => void;
  onSubmit: (event: React.FormEvent<HTMLFormElement>) => void;
};

export function AuthPanel({
  username,
  password,
  authMessage,
  onUsernameChange,
  onPasswordChange,
  onSubmit,
}: AuthPanelProps) {
  return (
    <form className="login-form" onSubmit={onSubmit}>
      <label htmlFor="username">Usuario</label>
      <input
        id="username"
        required
        value={username}
        onChange={(event) => onUsernameChange(event.target.value)}
      />
      <label htmlFor="password">Contraseña</label>
      <input
        id="password"
        required
        type="password"
        value={password}
        onChange={(event) => onPasswordChange(event.target.value)}
      />
      <button type="submit">Iniciar sesión</button>
      {authMessage && <p role="alert">{authMessage}</p>}
    </form>
  );
}
