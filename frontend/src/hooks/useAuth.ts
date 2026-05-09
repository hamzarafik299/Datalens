import { useMutation } from "@tanstack/react-query";
import { login } from "@/services/api";
import { setToken } from "@/services/session";

export function useLogin() {
  return useMutation({
    mutationFn: ({ email, password }: { email: string; password: string }) =>
      login(email, password),
    onSuccess: (data) => {
      setToken(data.access_token);
    },
  });
}

