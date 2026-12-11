// The card set. Each name matches an image in img/ (Name.webp, and INF_Name.webp for informs).
const CARDS = {
  base: ['Charles_Page','Thomas_Quaid','Christo_Chilton','Craig_Macauley','Danylo_Riwnyj','Dom_Jackson',
         'Jack_Lockwood','Jordan_Giles','Liam_Crowley','Nathan_Levitt','Nick_Tyrie','Ollie_Hucks',
         'Ollie_Snodden','Tobias_Dahlhaus','Tom_Doig'],
  informs: {                  // rider -> inform card
    Danylo_Riwnyj: 'INF_Danylo_Riwnyj',
    Dom_Jackson:   'INF_Dom_Jackson',
    Ollie_Hucks:   'INF_Ollie_Hucks'
  },
  legends: {                  // former riders -> legend card (gets its own slot in the collection)
    Robin_Mould:   'LEG_Robin_Mould'
  }
};
