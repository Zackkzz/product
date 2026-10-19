export function PrototypeState({ state }: { state: unknown }) {
  return <details className="state-view"><summary>Prototype state</summary><pre>{JSON.stringify(state, null, 2)}</pre></details>;
}
