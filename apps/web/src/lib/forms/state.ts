export type FormState = {
  error: string | null;
};

export const INITIAL_FORM_STATE: FormState = { error: null };
export const SUCCESS_FORM_STATE: FormState = { error: null };
export const INVALID_FORM_MESSAGE =
  "Some fields are missing or not valid. Check them and try again.";
