
export function useRandomUtil() { 

    const createRandomString = (len) => { 
        var chars = 'ABCDEFGHJKMNPQRSTWXYZabcdefhijkmnprstwxyz0123456789';
        var str = '';
        for (var i = 0; i < len; i++) { 
            var pos = Math.floor(Math.random() * chars.length); 
            str += chars.substring(pos, pos + 1); 
        }
        return str;
    }

    const generateUUID = () => {
        return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
            const r = Math.random() * 16 | 0;
            const v = c === 'x' ? r : (r & 0x3 | 0x8);
            return v.toString(16);
        });
    }

    return {
        createRandomString,
        generateUUID
    }
}