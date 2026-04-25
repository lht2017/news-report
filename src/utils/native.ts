import { StatusBar, Style } from "@capacitor/status-bar";
import { Keyboard } from "@capacitor/keyboard";
import { SplashScreen } from "@capacitor/splash-screen";
import { Share } from "@capacitor/share";

export async function initNativeFeatures() {
  try {
    await StatusBar.setStyle({ style: Style.Light });
    await SplashScreen.hide({ fadeOutDuration: 2000 });
  } catch (error) {
    console.error("初始化原生功能失败:", error);
  }
}

export async function handleKeyboardShow(callback: (height: number) => void) {
  try {
    Keyboard.addListener("keyboardWillShow", (info) => {
      callback(info.keyboardHeight);
    });
  } catch (error) {
    console.error("键盘监听失败:", error);
  }
}

export async function handleKeyboardHide(callback: () => void) {
  try {
    Keyboard.addListener("keyboardDidHide", () => {
      callback();
    });
  } catch (error) {
    console.error("键盘隐藏监听失败:", error);
  }
}

export async function shareContent(title: string, url?: string) {
  try {
    const shareUrl = url || window.location.href;
    await Share.share({
      title: title,
      text: title,
      url: shareUrl,
      dialogTitle: "分享财经快讯",
    });
  } catch (error) {
    console.error("分享失败:", error);
  }
}
