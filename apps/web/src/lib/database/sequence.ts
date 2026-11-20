export async function runInSequence<TInput>(
  inputs: TInput[],
  action: (input: TInput) => Promise<void>,
): Promise<void> {
  await inputs.reduce((previous, input) => previous.then(() => action(input)), Promise.resolve());
}
