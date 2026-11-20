import Image from "next/image";

type PathwayProperties = {
  message: string;
};

export function Pathway({ message }: PathwayProperties) {
  return (
    <div className="relative mt-8 overflow-hidden rounded-panel border border-line">
      <Image
        src="/branding/path.webp"
        alt=""
        width={1600}
        height={900}
        sizes="(min-width: 1024px) 960px, 100vw"
        className="h-48 w-full object-cover"
      />
      <p className="px-6 py-6 text-bone">{message}</p>
    </div>
  );
}
