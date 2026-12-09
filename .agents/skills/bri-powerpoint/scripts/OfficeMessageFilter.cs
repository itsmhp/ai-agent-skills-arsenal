using System;
using System.Runtime.InteropServices;
using System.Threading;

namespace BriPowerPoint
{
    [ComImport, Guid("00000016-0000-0000-C000-000000000046")]
    [InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface IMessageFilter
    {
        [PreserveSig]
        int HandleInComingCall(int callType, IntPtr taskCaller, int tickCount, IntPtr interfaceInfo);
        [PreserveSig]
        int RetryRejectedCall(IntPtr taskCallee, int tickCount, int rejectType);
        [PreserveSig]
        int MessagePending(IntPtr taskCallee, int tickCount, int pendingType);
    }

    [ComVisible(true), ClassInterface(ClassInterfaceType.None)]
    public sealed class OfficeMessageFilter : IMessageFilter, IDisposable
    {
        private IMessageFilter previous;
        private bool registered;
        private int registrationThread;

        [DllImport("ole32.dll")]
        private static extern int CoRegisterMessageFilter(IMessageFilter newFilter, out IMessageFilter oldFilter);

        public static OfficeMessageFilter Register()
        {
            if (Thread.CurrentThread.GetApartmentState() != ApartmentState.STA)
                throw new InvalidOperationException("PowerPoint automation requires an STA thread.");
            var filter = new OfficeMessageFilter();
            Marshal.ThrowExceptionForHR(CoRegisterMessageFilter(filter, out filter.previous));
            filter.registrationThread = Thread.CurrentThread.ManagedThreadId;
            filter.registered = true;
            return filter;
        }

        public int HandleInComingCall(int callType, IntPtr taskCaller, int tickCount, IntPtr interfaceInfo)
        {
            return 0;
        }

        public int RetryRejectedCall(IntPtr taskCallee, int tickCount, int rejectType)
        {
            return rejectType == 2 && tickCount >= 0 && tickCount < 8000 ? 100 : -1;
        }

        public int MessagePending(IntPtr taskCallee, int tickCount, int pendingType)
        {
            return 2;
        }

        public void Dispose()
        {
            if (!registered) return;
            if (Thread.CurrentThread.ManagedThreadId != registrationThread)
                throw new InvalidOperationException("Restore the COM filter on its registration thread.");
            IMessageFilter removed;
            Marshal.ThrowExceptionForHR(CoRegisterMessageFilter(previous, out removed));
            registered = false;
            previous = null;
            GC.KeepAlive(this);
        }
    }
}
