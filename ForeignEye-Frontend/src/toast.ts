// src/toast.ts
import { createToaster } from "@chakra-ui/react";

export const toaster = createToaster({
  placement: "top", // 알림이 뜨는 위치 (top, bottom 등)
  pauseOnPageIdle: true,
});