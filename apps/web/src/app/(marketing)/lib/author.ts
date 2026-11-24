export type AuthorRole = "bot" | "member";

export type AvatarFallback = "initials" | "identicon";

export type Author = {
  name: string;
  role: AuthorRole;
  avatar: string | null;
  fallback: AvatarFallback;
  initials: string;
  color: string;
};
