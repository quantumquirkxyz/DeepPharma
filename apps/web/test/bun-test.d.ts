declare module "bun:test" {
  // Bun's matcher surface is supplied by the runtime.
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  export const expect: any;
}
