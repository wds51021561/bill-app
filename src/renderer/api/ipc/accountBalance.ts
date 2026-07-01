import { IpcResponse, IpcType } from "@shared/types";
import { sendIpc } from "@renderer/common/util/ipcUtil";

export const accountBalanceIpc = {
  save: async (
    param?: any,
    success?: (resp: IpcResponse) => void,
    errTip?: string,
    fail?: (resp: IpcResponse) => void,
  ): Promise<void> =>
    await sendIpc(IpcType.ACCOUNT_BALANCE_SAVE, param, success, errTip, fail),
  deleteMonth: async (
    param?: any,
    success?: (resp: IpcResponse) => void,
    errTip?: string,
    fail?: (resp: IpcResponse) => void,
  ): Promise<void> =>
    await sendIpc(
      IpcType.ACCOUNT_BALANCE_DELETE_MONTH,
      param,
      success,
      errTip,
      fail,
    ),
  findAll: async (
    param?: any,
    success?: (resp: IpcResponse) => void,
    errTip?: string,
    fail?: (resp: IpcResponse) => void,
  ): Promise<void> =>
    await sendIpc(
      IpcType.ACCOUNT_BALANCE_FIND_ALL,
      param,
      success,
      errTip,
      fail,
    ),
  findAccounts: async (
    param?: any,
    success?: (resp: IpcResponse) => void,
    errTip?: string,
    fail?: (resp: IpcResponse) => void,
  ): Promise<void> =>
    await sendIpc(
      IpcType.ACCOUNT_BALANCE_FIND_ACCOUNTS,
      param,
      success,
      errTip,
      fail,
    ),
};
