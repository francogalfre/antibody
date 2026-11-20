type EmptyProperties = {
  message: string;
};

export function Empty({ message }: EmptyProperties) {
  return <p className="py-8 text-muted">{message}</p>;
}
